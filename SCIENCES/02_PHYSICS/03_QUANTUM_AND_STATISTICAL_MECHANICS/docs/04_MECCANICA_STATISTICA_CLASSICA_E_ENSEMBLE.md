# Capitolo 04 — Meccanica Statistica Classica ed Ensemble

> **Corso**: 03 — Meccanica Quantistica e Meccanica Statistica  
> **Obiettivi**: Collegare la dinamica microscopica alla termodinamica macroscopica tramite l'entropia di Boltzmann $S = k_B \ln\Omega$, padroneggiare i tre ensemble statistici (Microcanonico, Canonico, Gran Canonico), la Funzione di Partizione $Z$, il teorema di equipartizione e la distribuzione di Maxwell-Boltzmann.

---

## 1. Microstati, Macrostati ed Entropia di Boltzmann

Un sistema macroscopico ($N \sim 10^{23}$ particelle) è descritto da poche variabili macroscopiche (**macrostato**, es. $E, V, N$), compatibili con un numero gigantesco $\Omega(E, V, N)$ di configurazioni microscopiche distinte (**microstati**).

- **Postulato Fondamentale della Meccanica Statistica**: per un sistema isolato all'equilibrio, tutti i microstati accessibili con la stessa energia $E$ sono **equiprobabili** ($P_i = 1/\Omega$).
- **Formula dell'Entropia di Boltzmann**:
  $$\boxed{S(E, V, N) = k_B \ln \Omega(E, V, N)}$$
  dove $k_B = 1.381 \times 10^{-23}\,\text{J/K}$. Da questa sola formula discendono l'additività dell'entropia ($\Omega_{\text{tot}} = \Omega_1 \Omega_2 \implies S_{\text{tot}} = S_1 + S_2$) e la definizione microscopica di temperatura e pressione:
  $$\frac{1}{T} = \left(\frac{\partial S}{\partial E}\right)_{V,N}, \qquad \frac{P}{T} = \left(\frac{\partial S}{\partial V}\right)_{E,N}, \qquad -\frac{\mu}{T} = \left(\frac{\partial S}{\partial N}\right)_{E,V}$$

---

## 2. I Tre Ensemble Fondamentali

```mermaid
flowchart TD
    MIC["Ensemble Microcanonico (E, V, N)<br/>Sistema Isolato<br/>Potenziale: S = k_B ln Ω"]
    CAN["Ensemble Canonico (T, V, N)<br/>Contatto Termico con Bagno T<br/>Potenziale: F = -k_B T ln Z"]
    GCAN["Ensemble Gran Canonico (T, V, μ)<br/>Scambio di Calore e Particelle<br/>Potenziale: Φ_G = -k_B T ln 𝒵"]

    MIC -->|"Apre scambio energia"| CAN -->|"Apre scambio particelle"| GCAN
```

Nel limite termodinamico ($N \to \infty, V \to \infty, N/V = \text{cost}$), i tre ensemble producono le **stesse equazioni di stato** (equivalenza degli ensemble), con fluttuazioni relative $O(1/\sqrt{N}) \sim 10^{-12}$.

| Ensemble | Variabili Fissate | Probabilità Microstato $i$ | Funzione di Partizione | Ponte Termodinamico |
| :--- | :---: | :---: | :---: | :---: |
| **Microcanonico** | $(E, V, N)$ | $p_i = \frac{1}{\Omega}$ | $\Omega(E,V,N)$ | $S = k_B \ln\Omega$ |
| **Canonico** | $(T, V, N)$ | $p_i = \frac{e^{-\beta E_i}}{Z}$ | $Z = \sum_i e^{-\beta E_i}$ | $F = -k_B T \ln Z$ |
| **Gran Canonico** | $(T, V, \mu)$ | $p_i = \frac{e^{-\beta(E_i - \mu N_i)}}{\mathcal{Z}}$ | $\mathcal{Z} = \sum_{N=0}^\infty z^N Z_N$ | $\Phi_G = -PV = -k_B T \ln\mathcal{Z}$ |

*(dove $\beta \equiv \frac{1}{k_B T}$ e la fugacità è $z \equiv e^{\beta \mu}$).*

---

## 3. Ensemble Canonico e Funzione di Partizione $Z$

La **Funzione di Partizione Canonica** $Z(T, V, N) = \sum_i e^{-\beta E_i}$ contiene *tutta* l'informazione termodinamica del sistema:
- **Energia Libera di Helmholtz**: $F = -k_B T \ln Z$
- **Energia Media**: $\langle E \rangle = U = -\frac{\partial \ln Z}{\partial \beta} = k_B T^2 \frac{\partial \ln Z}{\partial T}$
- **Capacità Termica e Fluttuazioni**: $C_V = \left(\frac{\partial U}{\partial T}\right)_V = \frac{\langle E^2 \rangle - \langle E \rangle^2}{k_B T^2} = \frac{\text{Var}(E)}{k_B T^2}$ (teorema fluttuazione-dissipazione!)
- **Pressione ed Entropia**: $P = -\left(\frac{\partial F}{\partial V}\right)_{T,N}$, $\quad S = -\left(\frac{\partial F}{\partial T}\right)_{V,N} = k_B(\ln Z + \beta U)$.

### 3.1 Gas Ideale Classico e Paradosso di Gibbs
Per $N$ particelle identiche di massa $m$ in un volume $V$, integrando sullo spazio delle fasi con cella elementare quantistica $h^{3N}$ e fattore di indistinguibilità $1/N!$ (che risolve il **Paradosso di Gibbs** rendendo $S$ estensiva):
$$Z_N = \frac{1}{N!}\left(\frac{V}{\lambda_{\text{th}}^3}\right)^N, \qquad \lambda_{\text{th}} = \frac{h}{\sqrt{2\pi m k_B T}} \quad (\text{lunghezza d'onda termica di de Broglie})$$
Da $F = -k_B T \ln Z_N$ (usando Stirling $\ln N! \approx N\ln N - N$) si ricavano immediatamente $PV = N k_B T$, $U = \frac{3}{2}N k_B T$ e la celebre **Equazione di Sackur-Tetrode** per l'entropia del gas ideale monoatomico:
$$S = N k_B \left[\ln\left(\frac{V}{N\lambda_{\text{th}}^3}\right) + \frac{5}{2}\right]$$

---

## 4. Equipartizione dell'Energia e Distribuzione di Maxwell-Boltzmann

### 4.1 Teorema di Equipartizione dell'Energia
Nel regime classico, ogni termine **quadratico** nell'Hamiltoniana (es. $p_x^2/(2m)$ o $\frac{1}{2}kx^2$) contribuisce all'energia media con esattamente $\frac{1}{2}k_B T$ per particella:
- Gas monoatomico (3 traslazioni): $U = \frac{3}{2}Nk_B T \implies C_V = \frac{3}{2}R$.
- Gas biatomico (3 trasl. + 2 rotaz. a $T$ ambiente): $C_V = \frac{5}{2}R$ (ad alte $T$ si attiva la vibrazione: $+\frac{2}{2}R = \frac{7}{2}R$).
- Solido cristallino di $N$ atomi (3 trasl. + 3 potenziali armonici): **Legge di Dulong-Petit** $C_V = 3R$ (che fallisce a basse $T$ per effetti quantistici — risolti da Einstein e Debye!).

### 4.2 Distribuzione delle Velocità di Maxwell-Boltzmann
Integrando il fattore di Boltzmann $e^{-mv^2/(2k_B T)}$ sulle direzioni angolari ($4\pi v^2\,dv$):
$$f(v)\,dv = 4\pi \left(\frac{m}{2\pi k_B T}\right)^{3/2} v^2 \exp\left(-\frac{mv^2}{2k_B T}\right) dv$$
Velocità caratteristiche:
- **Più probabile**: $v_p = \sqrt{\frac{2k_B T}{m}}$
- **Media**: $\langle v \rangle = \sqrt{\frac{8k_B T}{\pi m}}$
- **Quadratica media (rms)**: $v_{\text{rms}} = \sqrt{\langle v^2 \rangle} = \sqrt{\frac{3k_B T}{m}}$
