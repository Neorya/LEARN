# Esame ed Esercizi Svolti — Chimica Generale e Inorganica di Base

Questa raccolta contiene **15 problemi d'esame universitario** selezionati per coprire integralmente il programma del Corso 01. Prova a risolvere ciascun esercizio autonomamente prima di espandere la soluzione passo-passo.

---

### Esercizio 1 — Numeri Quantici e Configurazioni Elettroniche
Scrivi la configurazione elettronica condensata allo stato fondamentale di $\text{Cr}$ ($Z=24$), $\text{Fe}^{3+}$ ($Z=26$) e $\text{S}^{2-}$ ($Z=16$). Indica il numero di elettroni spaiati per ciascuna specie e verifica se la quaterna di numeri quantici $(n=3, l=2, m_l=-2, m_s=+\tfrac{1}{2})$ è valida.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

1. **$\text{Cr}$ ($Z=24$)**: eccezione di stabilità del sottoguscio semiriempito $3d^5$:
   $$[\text{Ar}]\,4s^1 3d^5 \implies \mathbf{6\text{ elettroni spaiati}}\text{ (paramagnetico)}.$$
2. **$\text{Fe}^{3+}$ ($Z=26$, 23 $e^-$)**: $\text{Fe}$ neutro è $[\text{Ar}]\,4s^2 3d^6$. Rimuovendo prima i due $e^-$ da $4s$ e poi uno da $3d$:
   $$[\text{Ar}]\,3d^5 \implies \mathbf{5\text{ elettroni spaiati}}\text{ (paramagnetico)}.$$
3. **$\text{S}^{2-}$ ($Z=16$, 18 $e^-$)**: isoelettronico con l'argon:
   $$[\text{Ne}]\,3s^2 3p^6 = [\text{Ar}] \implies \mathbf{0\text{ elettroni spaiati}}\text{ (diamagnetico)}.$$
4. **Quaterna $(3, 2, -2, +\tfrac{1}{2})$**: poiché $n=3$, $l$ può valere $0,1,2$ (valido, sottoguscio $3d$); per $l=2$, $m_l \in \{-2,-1,0,+1,+2\}$ (valido); $m_s = \pm\tfrac{1}{2}$ (valido). **Quaterna valida.**

</details>

---

### Esercizio 2 — Proprietà Periodiche e Serie Isoelettroniche
Ordina le seguenti specie per **raggio ionico crescente**: $\text{O}^{2-}$, $\text{F}^-$, $\text{Na}^+$, $\text{Mg}^{2+}$, $\text{Al}^{3+}$. Motiva fisicamente la risposta.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

Tutte e cinque le specie hanno esattamente **10 elettroni** ($1s^2 2s^2 2p^6$): formano una **serie isoelettronica**.
Poiché lo schermo elettronico $\sigma$ è pressoché identico, la carica nucleare efficace $Z_{\text{eff}} = Z - \sigma$ cresce con il numero atomico $Z$ ($\text{O}=8, \text{F}=9, \text{Na}=11, \text{Mg}=12, \text{Al}=13$), contraendo la nuvola elettronica.
Ordine di raggio ionico **crescente**:
$$\text{Al}^{3+} < \text{Mg}^{2+} < \text{Na}^+ < \text{F}^- < \text{O}^{2-}$$

</details>

---

### Esercizio 3 — Strutture di Lewis, VSEPR, Ibridazione e Polarità
Per $\text{SF}_4$, $\text{XeF}_4$ e $\text{NO}_3^-$ determina: struttura di Lewis, numero sterico (SN), geometria molecolare, ibridazione dell'atomo centrale e polarità.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

1. **$\text{SF}_4$**: $6 + 4(7) = 34\ e^-$. Lo zolfo forma 4 legami singoli con $\text{F}$ e trattiene 1 coppia solitaria $\implies \text{SN} = 5$ (geometria elettronica bipiramidale trigonale). La coppia solitaria occupa una posizione equatoriale $\implies$ geometria **a altalena (*seesaw*)**, ibridazione $sp^3d$, **polare** (dipoli non si annullano).
2. **$\text{XeF}_4$**: $8 + 4(7) = 36\ e^-$. Lo xeno ha 4 legami singoli e 2 coppie solitarie in posizione assiale opposta ($180^\circ$) $\implies \text{SN} = 6$, geometria **planare quadrata**, ibridazione $sp^3d^2$, **apolare** per simmetria.
3. **$\text{NO}_3^-$**: $5 + 3(6) + 1 = 24\ e^-$. Tre strutture di risonanza equivalenti con un legame $\text{N}=\text{O}$ e due $\text{N}-\text{O}^-$ (ordine di legame $4/3 = 1{,}33$). $\text{SN} = 3$ (0 LP) $\implies$ **trigonale planare**, $sp^2$, **apolare** (ione simmetrico).

</details>

---

### Esercizio 4 — Teoria degli Orbitali Molecolari (MO)
Costruisci la configurazione MO di $\text{N}_2$, $\text{N}_2^+$ e $\text{CN}^-$. Calcola l'ordine di legame e indica il comportamento magnetico di ciascuna specie.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

Per le biatomiche fino a $\text{N}_2$ vale il mescolamento $s-p$: $\sigma_{2s} < \sigma^*_{2s} < \pi_{2p} < \sigma_{2p} < \pi^*_{2p} < \sigma^*_{2p}$.
- **$\text{N}_2$** ($10\ e^-$ di valenza): $(\sigma_{2s})^2(\sigma^*_{2s})^2(\pi_{2p})^4(\sigma_{2p})^2$.
  $$\text{OL} = \frac{8 - 2}{2} = 3{,}0 \quad (\text{diamagnetico, 0 } e^- \text{ spaiati}).$$
- **$\text{N}_2^+$** ($9\ e^-$): si rimuove un $e^-$ da $\sigma_{2p} \implies (\sigma_{2s})^2(\sigma^*_{2s})^2(\pi_{2p})^4(\sigma_{2p})^1$.
  $$\text{OL} = \frac{7 - 2}{2} = 2{,}5 \quad (\text{paramagnetico, 1 } e^- \text{ spaiato}).$$
- **$\text{CN}^-$** ($4 + 5 + 1 = 10\ e^-$): isoelettronico con $\text{N}_2$ e $\text{CO}$.
  $$\text{OL} = 3{,}0 \quad (\text{diamagnetico}).$$

</details>

---

### Esercizio 5 — Gas Ideali, Legge di Dalton e Densità
Un recipiente da $5{,}00\ \text{L}$ a $27{,}0^\circ\text{C}$ contiene $4{,}00\ \text{g}$ di $\text{He}$ ($M = 4{,}00\ \text{g/mol}$) e $14{,}0\ \text{g}$ di $\text{N}_2$ ($M = 28{,}0\ \text{g/mol}$). Calcola le pressioni parziali, la pressione totale e la densità della miscela gassosa.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

- Moli: $n(\text{He}) = \frac{4{,}00}{4{,}00} = 1{,}00\ \text{mol}$; $n(\text{N}_2) = \frac{14{,}0}{28{,}0} = 0{,}500\ \text{mol}$; $n_{\text{tot}} = 1{,}50\ \text{mol}$.
- Temperatura: $T = 27{,}0 + 273{,}15 = 300{,}15\ \text{K}$.
- Pressione totale:
  $$P_{\text{tot}} = \frac{n_{\text{tot}}RT}{V} = \frac{1{,}50 \cdot 0{,}08206 \cdot 300{,}15}{5{,}00} = 7{,}39\ \text{atm}$$
- Pressioni parziali:
  $$P(\text{He}) = \frac{1{,}00}{1{,}50} \cdot 7{,}39 = 4{,}93\ \text{atm}, \qquad P(\text{N}_2) = \frac{0{,}500}{1{,}50} \cdot 7{,}39 = 2{,}46\ \text{atm}$$
- Densità: $d = \frac{m_{\text{tot}}}{V} = \frac{4{,}00 + 14{,}0}{5{,}00} = 3{,}60\ \text{g/L}$.

</details>

---

### Esercizio 6 — Effusione di Graham e Velocità Quadratica Media
Un gas incognito effonde attraverso un foro a una velocità che è $0{,}500$ volte quella del metano $\text{CH}_4$ ($M = 16{,}04\ \text{g/mol}$) alla stessa temperatura. Calcola la massa molare del gas incognito e la sua $v_{\text{rms}}$ a $300\ \text{K}$.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

1. Legge di Graham:
   $$\frac{r_X}{r_{\text{CH}_4}} = \sqrt{\frac{M_{\text{CH}_4}}{M_X}} \implies 0{,}500 = \sqrt{\frac{16{,}04}{M_X}} \implies 0{,}250 = \frac{16{,}04}{M_X} \implies M_X = 64{,}16\ \text{g/mol}\ (\text{compatibile con }\text{SO}_2).$$
2. Velocità quadratica media ($M_X = 0{,}06416\ \text{kg/mol}$):
   $$v_{\text{rms}} = \sqrt{\frac{3RT}{M_X}} = \sqrt{\frac{3 \cdot 8{,}3145 \cdot 300}{0{,}06416}} = \sqrt{116\,630} = 341{,}5\ \text{m/s}.$$

</details>

---

### Esercizio 7 — Stechiometria, Reagente Limitante e Resa
Facendo reagire $25{,}0\ \text{g}$ di $\text{Fe}_2\text{O}_3$ ($M = 159{,}7\ \text{g/mol}$) con $12{,}0\ \text{g}$ di $\text{CO}$ ($M = 28{,}01\ \text{g/mol}$) secondo la reazione:
$$\text{Fe}_2\text{O}_3(s) + 3\text{CO}(g) \to 2\text{Fe}(s) + 3\text{CO}_2(g)$$
si ottengono sperimentalmente $13{,}5\ \text{g}$ di $\text{Fe}$ ($M = 55{,}85\ \text{g/mol}$). Determina il reagente limitante, la resa teorica e la resa percentuale.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

- Moli iniziali: $n(\text{Fe}_2\text{O}_3) = \frac{25{,}0}{159{,}7} = 0{,}1565\ \text{mol}$; $n(\text{CO}) = \frac{12{,}0}{28{,}01} = 0{,}4284\ \text{mol}$.
- Confronto stechiometrico: $\frac{0{,}1565}{1} = 0{,}1565$ vs $\frac{0{,}4284}{3} = 0{,}1428$. Poiché $0{,}1428 < 0{,}1565$, **$\text{CO}$ è il reagente limitante**.
- Moli teoriche di $\text{Fe}$: $n(\text{Fe}) = \frac{2}{3} \cdot 0{,}4284 = 0{,}2856\ \text{mol}$.
- Resa teorica: $m_{\text{teor}}(\text{Fe}) = 0{,}2856 \cdot 55{,}85 = 15{,}95\ \text{g}$.
- Resa percentuale: $\eta\% = \frac{13{,}5}{15{,}95} \times 100 = \mathbf{84{,}6\%}$.

</details>

---

### Esercizio 8 — Bilanciamento Redox in Ambiente Acido
Bilancia la seguente reazione ionica in ambiente acido usando il metodo delle semireazioni:
$$\text{MnO}_4^-(aq) + \text{Fe}^{2+}(aq) \to \text{Mn}^{2+}(aq) + \text{Fe}^{3+}(aq)$$

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

1. **Riduzione** ($\text{Mn}$ passa da $+7$ a $+2$):
   $$\text{MnO}_4^- + 8\text{H}^+ + 5e^- \to \text{Mn}^{2+} + 4\text{H}_2\text{O}$$
2. **Ossidazione** ($\text{Fe}$ passa da $+2$ a $+3$):
   $$\text{Fe}^{2+} \to \text{Fe}^{3+} + e^-$$
3. Moltiplichiamo l'ossidazione per 5 e sommiamo:
   $$\mathbf{\text{MnO}_4^-(aq) + 5\text{Fe}^{2+}(aq) + 8\text{H}^+(aq) \to \text{Mn}^{2+}(aq) + 5\text{Fe}^{3+}(aq) + 4\text{H}_2\text{O}(l)}$$
4. Verifica cariche: $(-1) + 5(+2) + 8(+1) = +17$ a sinistra; $(+2) + 5(+3) = +17$ a destra. Perfettamente bilanciata!

</details>

---

### Esercizio 9 — Proprietà Colligative (Abbassamento Crioscopico)
Sciogliendo $11{,}7\ \text{g}$ di $\text{NaCl}$ ($M = 58{,}44\ \text{g/mol}$, elettrolita forte ideale $i=2$) in $500\ \text{g}$ di acqua ($K_{\text{cr}} = 1{,}86\ ^\circ\text{C}\cdot\text{kg/mol}$), qual è il punto di congelamento della soluzione?

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

- Moli di $\text{NaCl}$: $n = \frac{11{,}7}{58{,}44} = 0{,}2002\ \text{mol}$.
- Molalità: $m = \frac{0{,}2002\ \text{mol}}{0{,}500\ \text{kg}} = 0{,}4004\ \text{mol/kg}$.
- Abbassamento crioscopico: $\Delta T_{\text{cr}} = i \cdot K_{\text{cr}} \cdot m = 2 \cdot 1{,}86 \cdot 0{,}4004 = 1{,}49^\circ\text{C}$.
- Punto di congelamento: $T_{\text{cr}} = 0{,}00 - 1{,}49 = \mathbf{-1{,}49^\circ\text{C}}$.

</details>

---

### Esercizio 10 — Equilibrio Chimico ($K_c$, $K_p$ e Tabella ICE)
Per l'equilibrio $\text{H}_2(g) + \text{I}_2(g) \rightleftharpoons 2\text{HI}(g)$ a $450^\circ\text{C}$, $K_c = 49{,}0$. In un recipiente da $1{,}00\ \text{L}$ si introducono $0{,}500\ \text{mol}$ di $\text{H}_2$ e $0{,}500\ \text{mol}$ di $\text{I}_2$. Calcola le concentrazioni all'equilibrio e il valore di $K_p$.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

- Tabella ICE ($[\text{H}_2]_0 = [\text{I}_2]_0 = 0{,}500\ \text{M}$, $[\text{HI}]_0 = 0$):
  $[\text{H}_2] = 0{,}500 - x$, $[\text{I}_2] = 0{,}500 - x$, $[\text{HI}] = 2x$.
- Equazione di equilibrio:
  $$K_c = \frac{(2x)^2}{(0{,}500 - x)^2} = 49{,}0$$
- Estraendo la radice quadrata (poiché entrambi i membri sono quadrati perfetti e positivi):
  $$\frac{2x}{0{,}500 - x} = 7{,}00 \implies 2x = 3{,}50 - 7x \implies 9x = 3{,}50 \implies x = 0{,}389\ \text{M}$$
- Concentrazioni all'equilibrio: $[\text{H}_2] = [\text{I}_2] = 0{,}111\ \text{M}$, $[\text{HI}] = 0{,}778\ \text{M}$.
- Poiché $\Delta n_{\text{gas}} = 2 - (1+1) = 0$, si ha $K_p = K_c(RT)^0 = \mathbf{49{,}0}$.

</details>

---

### Esercizio 11 — pH di un Acido Debole e Grado di Dissociazione
Calcola il pH e il grado di dissociazione percentuale ($\alpha\%$) di una soluzione $0{,}10\ \text{M}$ di acido acetico $\text{CH}_3\text{COOH}$ ($K_a = 1{,}8 \times 10^{-5}$).

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

- Verifica approssimazione: $\frac{C_a}{K_a} = \frac{0{,}10}{1{,}8 \times 10^{-5}} = 5555 \gg 100 \implies$ approssimazione $C_a - x \approx C_a$ valida.
- Concentrazione idrogenionica:
  $$[\text{H}_3\text{O}^+] = x = \sqrt{K_a C_a} = \sqrt{1{,}8 \times 10^{-5} \cdot 0{,}10} = \sqrt{1{,}8 \times 10^{-6}} = 1{,}34 \times 10^{-3}\ \text{M}$$
- $\text{pH} = -\log_{10}(1{,}34 \times 10^{-3}) = \mathbf{2{,}87}$.
- Grado di dissociazione: $\alpha\% = \frac{1{,}34 \times 10^{-3}}{0{,}10} \times 100 = \mathbf{1{,}34\%}$ ($<5\%$, conferma la validità dell'approssimazione).

</details>

---

### Esercizio 12 — Titolazione Acido Debole con Base Forte al Punto di Equivalenza
Si titolano $50{,}0\ \text{mL}$ di $\text{HCOOH}$ $0{,}200\ \text{M}$ ($K_a = 1{,}8 \times 10^{-4}$) con $\text{NaOH}$ $0{,}200\ \text{M}$. Calcola il pH al punto di equivalenza.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

- Al punto di equivalenza $n(\text{NaOH}) = n(\text{HCOOH}) = 0{,}0500 \cdot 0{,}200 = 0{,}0100\ \text{mol}$, quindi $V_{\text{NaOH}} = 50{,}0\ \text{mL}$ e $V_{\text{tot}} = 100{,}0\ \text{mL}$.
- Tutto l'acido formico si è trasformato in formiato $\text{HCOO}^-$ con concentrazione:
  $$C_b = \frac{0{,}0100\ \text{mol}}{0{,}100\ \text{L}} = 0{,}100\ \text{M}$$
- Idrolisi basica ($\text{HCOO}^- + \text{H}_2\text{O} \rightleftharpoons \text{HCOOH} + \text{OH}^-$):
  $$K_b = \frac{K_w}{K_a} = \frac{1{,}0 \times 10^{-14}}{1{,}8 \times 10^{-4}} = 5{,}56 \times 10^{-11}$$
- $[\text{OH}^-] = \sqrt{K_b C_b} = \sqrt{5{,}56 \times 10^{-11} \cdot 0{,}100} = 2{,}36 \times 10^{-6}\ \text{M}$.
- $\text{pOH} = -\log_{10}(2{,}36 \times 10^{-6}) = 5{,}63 \implies \text{pH} = 14{,}00 - 5{,}63 = \mathbf{8{,}37}$ (basico, come atteso!).

</details>

---

### Esercizio 13 — Solubilità ($K_{ps}$) ed Effetto dello Ione Comune
Il prodotto di solubilità di $\text{PbI}_2$ a $25^\circ\text{C}$ è $K_{ps} = 7{,}1 \times 10^{-9}$. Calcola la solubilità molare $s$ di $\text{PbI}_2$: (a) in acqua pura; (b) in una soluzione $0{,}10\ \text{M}$ di $\text{KI}$.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

Equilibrio: $\text{PbI}_2(s) \rightleftharpoons \text{Pb}^{2+}(aq) + 2\text{I}^-(aq)$, $K_{ps} = [\text{Pb}^{2+}][\text{I}^-]^2$.
- **(a) In acqua pura**: $[\text{Pb}^{2+}] = s$, $[\text{I}^-] = 2s$:
  $$K_{ps} = s(2s)^2 = 4s^3 \implies s = \sqrt[3]{\frac{7{,}1 \times 10^{-9}}{4}} = \sqrt[3]{1{,}775 \times 10^{-9}} = \mathbf{1{,}21 \times 10^{-3}\ \text{M}}$$
- **(b) In $\text{KI}\ 0{,}10\ \text{M}$**: $[\text{I}^-] = 0{,}10 + 2s' \approx 0{,}10\ \text{M}$:
  $$7{,}1 \times 10^{-9} = s'(0{,}10)^2 \implies s' = \frac{7{,}1 \times 10^{-9}}{1{,}0 \times 10^{-2}} = \mathbf{7{,}1 \times 10^{-7}\ \text{M}}$$
  La solubilità si riduce di oltre 1700 volte per effetto dello ione comune!

</details>

---

### Esercizio 14 — Cella Galvanica, Equazione di Nernst e $\Delta G^\circ$
Data la cella $\text{Fe}(s) \mid \text{Fe}^{2+}(0{,}010\ \text{M}) \parallel \text{Cu}^{2+}(0{,}50\ \text{M}) \mid \text{Cu}(s)$ a $298\ \text{K}$, con $E^\circ(\text{Cu}^{2+}/\text{Cu}) = +0{,}34\ \text{V}$ ed $E^\circ(\text{Fe}^{2+}/\text{Fe}) = -0{,}44\ \text{V}$, calcola $E^\circ_{\text{cella}}$, $\Delta G^\circ$ (in kJ/mol) ed $E_{\text{cella}}$.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

Reazione ($n = 2$): $\text{Fe}(s) + \text{Cu}^{2+}(aq) \to \text{Fe}^{2+}(aq) + \text{Cu}(s)$.
1. $E^\circ_{\text{cella}} = +0{,}34 - (-0{,}44) = \mathbf{+0{,}78\ \text{V}}$.
2. $\Delta G^\circ = -nFE^\circ_{\text{cella}} = -2 \cdot 96\,485 \cdot 0{,}78 = -150\,517\ \text{J/mol} = \mathbf{-150{,}5\ \text{kJ/mol}}$.
3. Equazione di Nernst ($Q = \frac{[\text{Fe}^{2+}]}{[\text{Cu}^{2+}]} = \frac{0{,}010}{0{,}50} = 0{,}020$):
   $$E_{\text{cella}} = 0{,}78 - \frac{0{,}0592}{2}\log_{10}(0{,}020) = 0{,}78 - 0{,}0296(-1{,}70) = 0{,}78 + 0{,}050 = \mathbf{+0{,}83\ \text{V}}.$$

</details>

---

### Esercizio 15 — Elettrolisi e Leggi di Faraday
Una corrente costante di $2{,}50\ \text{A}$ attraversa per $1{,}50\ \text{ore}$ una soluzione acquosa di $\text{CuSO}_4$. Calcola la massa di rame metallico ($M = 63{,}55\ \text{g/mol}$) depositata al catodo.

<details>
<summary><strong>Mostra soluzione passo-passo</strong></summary>

Semireazione catodica: $\text{Cu}^{2+}(aq) + 2e^- \to \text{Cu}(s) \implies z = 2$.
- Tempo in secondi: $t = 1{,}50 \cdot 3600 = 5400\ \text{s}$.
- Carica totale: $Q = I \cdot t = 2{,}50 \cdot 5400 = 13\,500\ \text{C}$.
- Legge di Faraday:
  $$m = \frac{Q \cdot M}{z \cdot F} = \frac{13\,500 \cdot 63{,}55}{2 \cdot 96\,485} = \mathbf{4{,}45\ \text{g di Cu}}.$$

</details>
