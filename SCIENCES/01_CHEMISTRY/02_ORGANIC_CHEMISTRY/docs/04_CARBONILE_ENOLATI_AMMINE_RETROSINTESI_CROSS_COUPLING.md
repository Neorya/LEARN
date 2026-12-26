# Capitolo 4 — Chimica del Carbonile, Enolati, Ammine, Retrosintesi e Cross-Coupling

## 1. Aldeidi e Chetoni: Addizione Nucleofila

Il gruppo carbonilico $\text{C}^{\delta+}=\text{O}^{\delta-}$ subisce **addizione nucleofila** sul carbonio elettrofilo. Le **aldeidi sono più reattive dei chetoni** per minor ingombro sterico e minor donazione induttiva dei gruppi alchilici.

### Reazioni Fondamentali di Aldeidi e Chetoni
- **Riduzione ad alcoli**: $\text{NaBH}_4$ (selettivo per aldeidi/chetoni; non riduce esteri) o $\text{LiAlH}_4$ (riducente forte; riduce anche esteri, acidi, ammidi e nitrili).
- **Reattivi di Grignard ($\text{R-MgBr}$)** e organolitio ($\text{R-Li}$): formano legami $\text{C}-\text{C}$ (in ambiente rigorosamente anidro!).
  - Formaldeide ($\text{HCHO}$) $\to$ alcol $1^\circ$; aldeide $\to$ alcol $2^\circ$; chetone (o estere con 2 eq.) $\to$ alcol $3^\circ$.
- **Formazione di acetali** ($\text{R'OH}$ in eccesso, $\text{H}^+$ catalitico, rimozione di $\text{H}_2\text{O}$): reazione reversibile usata come **gruppo protettore** dei carbonili contro basi e Grignard (stabili in base, idrolizzati da $\text{H}_3\text{O}^+$).
- **Immine ed Enammine** (pH ottimale $\approx 4\text{–}5$): ammina $1^\circ \to$ immina ($\text{C=NR}$); ammina $2^\circ \to$ enammina ($\text{C=C-NR}_2$).
- **Reazione di Wittig**: converte $\text{C=O}$ in $\text{C=C}$ mediante un'ilide di fosforo ($\text{Ph}_3\text{P}^+-\text{C}^-\text{HR}$), senza ambiguità sulla posizione del doppio legame.

---

## 2. Derivati degli Acidi Carbossilici: Sostituzione Nucleofila Acilica (SNA)

I derivati degli acidi carbossilici ($\text{R-CO-L}$) reagiscono con meccanismo di **addizione–eliminazione** attraverso un **intermedio tetraedrico**. La velocità dipende dalla bontà del gruppo uscente $\text{L}^-$:
$$\underbrace{\text{R-COCl}}_{\text{Alogenuro acilico}} > \underbrace{\text{R-CO-O-COR}}_{\text{Anidride}} > \underbrace{\text{R-COOR'}}_{\text{Estere}} \approx \text{R-COOH} > \underbrace{\text{R-CONR'}_2}_{\text{Ammide}}$$
- **Regola aurea sintetica**: un derivato più reattivo può sempre essere convertito in uno meno reattivo (es. $\text{RCOCl} + \text{R'NH}_2 \to \text{ammide}$), ma per l'inverso occorre attivazione (es. $\text{RCOOH} + \text{SOCl}_2 \to \text{RCOCl}$, oppure accoppiamento peptidico con **DCC/EDC**).
- **Esterificazione di Fischer**: $\text{RCOOH} + \text{R'OH} \xrightleftharpoons{\text{H}^+} \text{RCOOR'} + \text{H}_2\text{O}$ (equilibrio spostato rimuovendo acqua o con eccesso di alcol).
- **Saponificazione**: idrolisi basica irreversibile di un estere con $\text{NaOH}$ (produce il sale carbossilato $\text{RCOO}^-\text{Na}^+$ e l'alcol).

---

## 3. Chimica degli Enolati: Condensazione Aldolica, Claisen e Michael

Gli idrogeni in posizione $\alpha$ a un carbonile sono acidi ($pK_a \approx 19\text{–}20$ per chetoni/aldeidi, $\approx 25$ per esteri, $\approx 9\text{–}13$ per composti $\beta$-dicarbonilici) perché l'**ione enolato** è stabilizzato per risonanza tra carbonio $\alpha$ e ossigeno.
- **Controllo cinetico vs termodinamico** su chetoni asimmetrici:
  - Base forte ingombrata a bassa $T$ (**LDA**, THF, $-78^\circ\text{C}$) $\implies$ **enolato cinetico** (meno sostituito).
  - Base moderata in solvente protico ($\text{NaOEt/EtOH}$, $25^\circ\text{C}$) $\implies$ **enolato termodinamico** (più sostituito).

### Reazioni Principali degli Enolati
1. **Condensazione Aldolica**: un enolato attacca un'aldeide/chetone formando un **$\beta$-idrossicarbonile** (aldolo), che per riscaldamento disidrata a **composto carbonilico $\alpha,\beta$-insaturo** (enone/enale).
2. **Condensazione di Claisen**: un enolato di estere attacca un altro estere (SNA, con uscita di $\text{RO}^-$) formando un **$\beta$-chetoestere** (forza motrice: deprotonazione finale del protono doppiamente acido tra i due carbonili; richiede work-up acido $\text{H}_3\text{O}^+$). La versione intramolecolare è la **ciclizzazione di Dieckmann**.
3. **Addizione di Michael (addizione coniugata 1,4)**: nucleofili "soffici" (enolati stabilizzati, cuprati $\text{R}_2\text{CuLi}$) attaccano il carbonio $\beta$ di un carbonile $\alpha,\beta$-insaturo. Combinata con una condensazione aldolica intramolecolare costituisce l'**anellazione di Robinson**.

---

## 4. Ammine, Retrosintesi e Cross-Coupling al Palladio

### 4.1 Ammine
- **Basicità**: le ammine alifatiche ($pK_{aH} \approx 10\text{–}11$) sono più basiche dell'ammoniaca ($9{,}25$) e molto più basiche dell'anilina ($4{,}6$, dove la coppia solitaria è delocalizzata nell'anello aromatico).
- **Sintesi pulita di ammine** (evitando la polialchilazione con $\text{R-X}$): **sintesi di Gabriel** (ftalimmide potassica per ammine $1^\circ$), riduzione di nitrili/ammidi/azidi, e **amminazione riduttiva** (aldeide/chetone + ammina + $\text{NaBH}_3\text{CN}$).
- **Sali di diazonio aromatici** ($\text{Ar-NH}_2 + \text{NaNO}_2/\text{HCl}, 0^\circ\text{C} \to \text{Ar-N}_2^+$): intermedi versatili per introdurre $-\text{Cl}, -\text{Br}, -\text{CN}$ (**Sandmeyer** con $\text{CuX}$), $-\text{I}$ ($\text{KI}$), $-\text{F}$ ($\text{HBF}_4$), $-\text{OH}$ ($\text{H}_2\text{O}, \Delta$) o $-\text{H}$ ($\text{H}_3\text{PO}_2$).

### 4.2 Analisi Retrosintetica
Si procede all'indietro dalla **molecola bersaglio (TM)** verso reagenti commerciali usando la freccia retrosintetica ($\Longrightarrow$) tramite disconnessioni di legami chiave in **sintoni** (frammenti ionici ideali) e relativi **equivalenti sintetici** (reagenti reali):
- Esempio: un alcol $2^\circ$ $\text{R-CH(OH)-R'}$ si disconnette in $\text{R-CHO}$ (elettrofilo) + $\text{R'-MgBr}$ (equivalente sintetico del sintone $\text{R'}^-$).
- Un $\beta$-idrossichetone o un enone $\alpha,\beta$-insaturo richiama immediatamente una disconnessione **aldolica**.

### 4.3 Cross-Coupling Catalizzato da Palladio(0): Suzuki-Miyaura e Heck
Rivoluzionarie reazioni di formazione di legami $\text{C}(sp^2)-\text{C}(sp^2)$ (Premio Nobel 2010):

```mermaid
flowchart LR
    PD0["Pd(0)L2"] -- "1. Addizione Ossidativa\n(+ Ar-X)" --> PD2A["Ar-Pd(II)(X)L2"]
    PD2A -- "2. Transmetallazione\n(+ R'-B(OH)2 + Base)" --> PD2B["Ar-Pd(II)(R')L2"]
    PD2B -- "3. Eliminazione Riduttiva\n(- Ar-R')" --> PD0
```

- **Suzuki-Miyaura**: $\text{Ar-X} + \text{R'-B(OH)}_2 \xrightarrow{\text{Pd(0), base}} \text{Ar-R'}$ (tollera molti gruppi funzionali, usa acidi boronici stabili e non tossici, mantiene la stereochimica dell'alchene).
- **Reazione di Heck**: $\text{Ar-X} + \text{CH}_2\text{=CH-R} \xrightarrow{\text{Pd(0), base}} \text{Ar-CH=CH-R}$ (preferenzialmente *trans* / $E$; procede per addizione ossidativa, inserzione migratoria dell'alchene e $\beta$-eliminazione di idruro).
