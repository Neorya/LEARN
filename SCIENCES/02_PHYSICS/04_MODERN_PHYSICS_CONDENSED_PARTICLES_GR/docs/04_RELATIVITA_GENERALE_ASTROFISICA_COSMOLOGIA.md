# Capitolo 4 — Relatività Generale, Astrofisica e Cosmologia

## 4.1 Il Principio di Equivalenza e la Geometria dello Spaziotempo

La gravità newtoniana ($F = G\frac{Mm}{r^2}$) è incompatibile con la Relatività Ristretta perché presuppone un'azione istantanea a distanza. Albert Einstein (1915) superò questo limite identificando la gravità con la **curvatura dello spaziotempo quadridimensionale**.

### Principio di Equivalenza
- **Principio di Equivalenza Debole (WEP)**: la massa inerziale $m_i$ è identica alla massa gravitazionale $m_g$ (verificato fino a $10^{-15}$ dalla missione MICROSCOPE). Tutti i corpi in caduta libera seguono la stessa traiettoria indipendentemente dalla loro composizione.
- **Principio di Equivalenza di Einstein (EEP)**: in una regione localmente piccola dello spaziotempo, un sistema di riferimento in caduta libera è fisicamente indistinguibile da un sistema inerziale nello spaziotempo piatto di Minkowski. Un'immediata conseguenza è il **redshift gravitazionale**: un fotone che risale un pozzo gravitazionale perde frequenza ($\frac{\Delta\nu}{\nu} \approx -\frac{\Delta\Phi}{c^2}$).

---

## 4.2 Geometria Differenziale: Metrica, Connessioni e Curvatura

Lo spaziotempo è una varietà pseudo-riemanniana 4D dotata di un **tensore metrico** simmetrico $g_{\mu\nu}(x)$ che definisce l'intervallo infinitesimo invariante (con convenzione $(-,+,+,+)$):

$$ds^2 = g_{\mu\nu}(x)\, dx^\mu dx^\nu$$

### Connessione di Levi-Civita e Derivata Covariante
Poiché la derivata parziale ordinaria $\partial_\mu V^\nu$ di un vettore non si trasforma come un tensore in coordinate curvilinee, si introduce la **derivata covariante**:

$$\nabla_\mu V^\nu = \partial_\mu V^\nu + \Gamma^\nu_{\mu\lambda} V^\lambda$$

dove i **simboli di Christoffel** (connessione di Levi-Civita, simmetrica e metric-compatible $\nabla_\rho g_{\mu\nu} = 0$) sono univocamente determinati dalla metrica:

$$\Gamma^\lambda_{\mu\nu} = \frac{1}{2} g^{\lambda\sigma} \left( \partial_\mu g_{\nu\sigma} + \partial_\nu g_{\mu\sigma} - \partial_\sigma g_{\mu\nu} \right)$$

### Equazione delle Geodetiche
Le particelle in caduta libera (non soggette ad altre forze) estremizzano il tempo proprio $\tau$ e seguono le **geodetiche** dello spaziotempo:

$$\frac{d^2 x^\mu}{d\tau^2} + \Gamma^\mu_{\alpha\beta} \frac{dx^\alpha}{d\tau} \frac{dx^\beta}{d\tau} = 0$$

Nel limite di campo debole e basse velocità ($v \ll c$, $g_{00} \approx -(1 + 2\Phi/c^2)$), l'equazione delle geodetiche si riduce esattamente alla legge di Newton $\ddot{\mathbf{x}} = -\nabla\Phi$.

### Tensori di Riemann, Ricci ed Einstein
La curvatura intrinseca dello spaziotempo (che misura la mancata commutazione delle derivate covarianti e la deviazione geodetica / forze di marea) è codificata nel **tensore di curvatura di Riemann**:

$$R^\rho_{\ \sigma\mu\nu} = \partial_\mu \Gamma^\rho_{\nu\sigma} - \partial_\nu \Gamma^\rho_{\mu\sigma} + \Gamma^\rho_{\mu\lambda}\Gamma^\lambda_{\nu\sigma} - \Gamma^\rho_{\nu\lambda}\Gamma^\lambda_{\mu\sigma}$$

Contraendo il primo e il terzo indice si ottengono il **tensore di Ricci** e lo **scalare di curvatura di Ricci**:

$$R_{\mu\nu} = R^\lambda_{\ \mu\lambda\nu}, \qquad R = g^{\mu\nu} R_{\mu\nu}$$

Il **tensore di Einstein** $G_{\mu\nu} = R_{\mu\nu} - \frac{1}{2} R g_{\mu\nu}$ soddisfa automaticamente l'identità di Bianchi contratta $\nabla^\mu G_{\mu\nu} = 0$, garantendo la conservazione locale dell'energia-impulso $\nabla^\mu T_{\mu\nu} = 0$.

---

## 4.3 Equazioni di Campo di Einstein

Le **Equazioni di Campo di Einstein (EFE)** collegano la geometria (lato sinistro) al contenuto di materia ed energia descritto dal tensore energia-impulso $T_{\mu\nu}$ (lato destro):

$$G_{\mu\nu} + \Lambda g_{\mu\nu} \equiv R_{\mu\nu} - \frac{1}{2} R g_{\mu\nu} + \Lambda g_{\mu\nu} = \frac{8\pi G}{c^4} T_{\mu\nu}$$

dove $\Lambda$ è la **costante cosmologica**. Come sintetizzò John Archibald Wheeler: *"Lo spaziotempo dice alla materia come muoversi; la materia dice allo spaziotempo come curvarsi."*

```mermaid
graph LR
    T["Tensore Energia-Impulso T_μν (Massa, Energia, Pressione)"] -->|"Equazioni di Einstein"| G["Metrica g_μν & Curvatura R_μν"]
    G -->|"Simboli di Christoffel Γ"| Geo["Equazione delle Geodetiche"]
    Geo -->|"Moto della materia e della luce"| T
```

---

## 4.4 Buchi Neri (Schwarzschild e Kerr) e Onde Gravitazionali

### Metrica di Schwarzschild (1916)
È l'unica soluzione esatta a simmetria sferica e statica nel vuoto ($T_{\mu\nu} = 0$, $\Lambda = 0$) attorno a una massa $M$:

$$ds^2 = -\left(1 - \frac{r_s}{r}\right) c^2 dt^2 + \left(1 - \frac{r_s}{r}\right)^{-1} dr^2 + r^2 (d\theta^2 + \sin^2\theta\, d\phi^2)$$

dove il **raggio di Schwarzschild** è:

$$r_s = \frac{2GM}{c^2} \approx 2.95\text{ km} \cdot \left(\frac{M}{M_\odot}\right)$$

- **$r = r_s$ (Orizzonte degli Eventi)**: è una singolarità di coordinate (eliminabile in coordinate di Kruskal-Szekeres), ma rappresenta una superficie causale di non ritorno oltre la quale nemmeno la luce può sfuggire.
- **$r = 0$**: vera singolarità di curvatura ($R_{\mu\nu\rho\sigma}R^{\mu\nu\rho\sigma} = \frac{12 r_s^2}{r^6} \to \infty$).
- **Sfera fotonica**: a $r = \frac{3}{2} r_s$ esistono orbite circolari instabili per i fotoni; l'orbita circolare stabile più interna (ISCO) per particelle massive è a $r = 3 r_s$.
- **Verifiche classiche**: precessione del perielio di Mercurio ($\Delta\phi = \frac{6\pi GM}{c^2 a(1-e^2)} \approx 43''/\text{secolo}$), deflessione della luce ($\Delta\theta = \frac{4GM}{c^2 b}$, doppia rispetto alla stima newtoniana), ritardo di Shapiro.

### Buchi Neri Rotanti: Metrica di Kerr (1963)
Un buco nero astrofisico reale ruota con momento angolare $J$ (parametro di spin $a = \frac{J}{Mc}$). La metrica di Kerr è assialsimmetrica e stazionaria, con:
- **Orizzonte degli eventi**: $r_+ = \frac{r_s}{2} + \sqrt{\left(\frac{r_s}{2}\right)^2 - a^2}$ (con limite estremo $a \le \frac{GM}{c^2}$).
- **Ergosfera**: regione esterna all'orizzonte delimitata da $r_E(\theta) = \frac{r_s}{2} + \sqrt{\left(\frac{r_s}{2}\right)^2 - a^2 \cos^2\theta}$ in cui il **trascinamento dello spaziotempo (*frame dragging*)** impedisce a qualunque oggetto di restare fermo rispetto alle stelle fisse; permette l'estrazione di energia rotazionale tramite il **processo di Penrose**.

### Onde Gravitazionali
Linearizzando la metrica attorno allo spaziotempo piatto, $g_{\mu\nu} = \eta_{\mu\nu} + h_{\mu\nu}$ ($|h_{\mu\nu}| \ll 1$), nel gauge armonico trasverso-a-traccia (TT) le EFE diventano un'equazione delle onde:

$$\Box \bar{h}_{\mu\nu} \equiv \left(-\frac{1}{c^2}\frac{\partial^2}{\partial t^2} + \nabla^2\right) \bar{h}_{\mu\nu} = 0$$

Le onde gravitazionali viaggiano alla velocità della luce $c$, hanno due polarizzazioni tensoriali indipendenti ($+$ e $\times$, corrispondenti a un gravitone di spin 2), e sono irradiate da masse con momento di **quadrupolo** variabile nel tempo (es. coalescenza di buchi neri binari o stelle di neutroni, rilevata per la prima volta da **LIGO** il 14 settembre 2015, evento GW150914, con deformazione relativa $h = \Delta L / L \sim 10^{-21}$).

---

## 4.5 Evoluzione Stellare e Modello Cosmologico $\Lambda\text{CDM}$

### Evoluzione Stellare e Oggetti Compatti
Una stella in sequenza principale è in equilibrio idrostatico tra gravità e pressione termica generata dalla fusione nucleare nel nucleo. Esaurito il combustibile nucleare, il destino dipende dalla massa iniziale $M$:
- **$M \lesssim 8 M_\odot$**: gigante rossa $\to$ nebulosa planetaria + **nana bianca**, sostenuta dalla pressione di degenerazione elettronica fino al **limite di Chandrasekhar** ($M_{\text{Ch}} \approx 1.44 M_\odot$).
- **$8 M_\odot \lesssim M \lesssim 20 M_\odot$**: supernova di tipo II (collasso del nucleo di ferro) $\to$ **stella di neutroni** (pulsar), sostenuta dalla pressione di degenerazione neutronica fino al limite di Tolman-Oppenheimer-Volkoff ($M_{\text{TOV}} \approx 2.1 - 2.3 M_\odot$).
- **$M \gtrsim 20 M_\odot$**: collasso gravitazionale completo in un **buco nero stellare**.

### Cosmologia Relativistica e Modello $\Lambda\text{CDM}$
Il **Principio Cosmologico** afferma che su larga scala ($> 100\text{ Mpc}$) l'Universo è omogeneo e isotropo. La metrica più generale compatibile è la **metrica FLRW** (Friedmann-Lemaître-Robertson-Walker):

$$ds^2 = -c^2 dt^2 + a^2(t) \left[ \frac{dr^2}{1 - k r^2} + r^2 (d\theta^2 + \sin^2\theta\, d\phi^2) \right]$$

dove $a(t)$ è il **fattore di scala** (con $a(t_0) = 1$ oggi) e $k \in \{-1, 0, +1\}$ è la curvatura spaziale. Il redshift cosmologico è legato ad $a(t)$ da $1 + z = \frac{1}{a(t_{\text{em}})}$.

Sostituendo la metrica FLRW e un fluido perfetto nelle equazioni di Einstein si ottengono le **equazioni di Friedmann** (con parametro di Hubble $H(t) = \frac{\dot{a}}{a}$):

$$H^2(t) = \left(\frac{\dot{a}}{a}\right)^2 = \frac{8\pi G}{3} \rho - \frac{k c^2}{a^2} + \frac{\Lambda c^2}{3}$$

$$\frac{\ddot{a}}{a} = -\frac{4\pi G}{3}\left(\rho + \frac{3p}{c^2}\right) + \frac{\Lambda c^2}{3}$$

Definendo la densità critica $\rho_c = \frac{3H_0^2}{8\pi G}$ e i parametri adimensionali $\Omega_i = \rho_i / \rho_c$, le osservazioni della **Radiazione Cosmica di Fondo (CMB)** (satellite Planck, $T_{\text{CMB}} = 2.725\text{ K}$) e delle Supernovae Ia fissano il modello standard **$\Lambda\text{CDM}$** (Universo spazialmente piatto, $k = 0$):

| Componente Cosmologica | Equazione di stato $w = p/(\rho c^2)$ | Scala con $a(t)$ | Frazione attuale $\Omega_{i,0}$ |
| :--- | :---: | :---: | :---: |
| **Energia Oscura ($\Lambda$)** | $w = -1$ | Costante ($a^0$) | $\approx 68.5\%$ |
| **Materia Oscura Fredda (CDM)** | $w = 0$ | $a^{-3}$ | $\approx 26.5\%$ |
| **Materia Barionica Ordinaria** | $w = 0$ | $a^{-3}$ | $\approx 4.9\%$ |
| **Radiazione ($\gamma, \nu$)** | $w = +1/3$ | $a^{-4}$ | $\approx 0.01\%$ |

L'età stimata dell'Universo è $t_0 \approx 13.8\text{ Gyr}$, con $H_0 \approx 67 - 73\text{ km s}^{-1}\text{ Mpc}^{-1}$ (attuale "tensione di Hubble").

---

## 4.6 Collegamenti con Embedded/IoT e Computer Graphics

### Embedded / IoT
- **Sistemi GNSS / GPS**: i satelliti GPS orbitano a $20\,200\text{ km}$ di quota a $v \approx 3.87\text{ km/s}$. La Relatività Ristretta rallenta i loro orologi atomici di $-7.2\ \mu\text{s/giorno}$, mentre la Relatività Generale (potenziale gravitazionale più debole in quota) li accelera di $+45.9\ \mu\text{s/giorno}$, per uno scarto netto di **$+38.7\ \mu\text{s/giorno}$**. Senza la correzione relativistica hard-coded nei ricevitori GPS/IoT, l'errore di posizionamento accumulerebbe oltre **$11\text{ km}$ al giorno**!

### Computer Graphics
- **Geodesic Ray-Marching (Buchi Neri e Lenti Gravitazionali)**: per renderizzare buchi neri realistici (come *Gargantua* in *Interstellar* o visualizzazioni dell'Event Horizon Telescope), gli shader GLSL/HLSL integrano numericamente (con RK4) l'equazione delle geodetiche nulle nella metrica di Schwarzschild o Kerr per ogni pixel, producendo l'anello fotonico, l'effetto Doppler relativistico del disco di accrescimento e il *gravitational lensing* dello sfondo stellare.
