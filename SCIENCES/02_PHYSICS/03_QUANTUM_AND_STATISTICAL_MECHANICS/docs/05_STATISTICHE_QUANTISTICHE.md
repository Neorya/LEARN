# Capitolo 05 — Statistiche Quantistiche: Fermi-Dirac e Bose-Einstein

> **Corso**: 03 — Meccanica Quantistica e Meccanica Statistica  
> **Obiettivi**: Derivare nell'ensemble gran canonico le distribuzioni di **Fermi-Dirac** e **Bose-Einstein**, comprendere il gas di elettroni degeneri nei metalli (Energia di Fermi), la legge di Planck per i fotoni e la **Condensazione di Bose-Einstein (BEC)**.

---

## 1. Derivazione Gran Canonica delle Statistiche Quantistiche

Quando la lunghezza d'onda termica di de Broglie diventa confrontabile o superiore alla distanza media interparticellare ($\lambda_{\text{th}} \gtrsim (V/N)^{1/3}$, ossia $n\lambda_{\text{th}}^3 \gtrsim 1$), la statistica classica di Maxwell-Boltzmann fallisce e domina l'indistinguibilità quantistica.

Nell'**Ensemble Gran Canonico**, per un gas ideale di particelle non interagenti con livelli di singola particella $\epsilon_k$, la funzione di gran partizione si fattorizza sul singolo stato $k$:
$$\mathcal{Z} = \prod_k \mathcal{Z}_k = \prod_k \left(\sum_{n_k} e^{-\beta(\epsilon_k - \mu)n_k}\right)$$

- **Fermioni** ($n_k \in \{0, 1\}$ per il Principio di Pauli):
  $$\mathcal{Z}_k^{\text{FD}} = 1 + e^{-\beta(\epsilon_k - \mu)}$$
- **Bosoni** ($n_k \in \{0, 1, 2, \dots\}$, serie geometrica convergente per $\mu < \epsilon_0$):
  $$\mathcal{Z}_k^{\text{BE}} = \frac{1}{1 - e^{-\beta(\epsilon_k - \mu)}}$$

Calcolando il **numero medio di occupazione** $\langle n_k \rangle = -\frac{1}{\beta}\frac{\partial \ln\mathcal{Z}_k}{\partial \epsilon_k}$ otteniamo le tre distribuzioni fondamentali della fisica:

$$\boxed{\langle n(\epsilon) \rangle = \frac{1}{e^{\beta(\epsilon - \mu)} + \alpha}}, \qquad \alpha = \begin{cases} +1 & \text{Fermi-Dirac (Fermioni)} \\ -1 & \text{Bose-Einstein (Bosoni)} \\ 0 & \text{Maxwell-Boltzmann (Limite Classico } e^{\beta(\epsilon-\mu)} \gg 1\text{)} \end{cases}$$

---

## 2. Statistica di Fermi-Dirac e Gas di Elettroni Degeneri

$$f_{\text{FD}}(\epsilon) = \frac{1}{e^{(\epsilon - \mu)/(k_B T)} + 1}$$

### 2.1 Limite di Temperatura Zero ($T \to 0$) ed Energia di Fermi
A $T = 0$, $f_{\text{FD}}(\epsilon)$ diventa una funzione a gradino: tutti gli stati con $\epsilon < E_F$ sono occupati ($f=1$) e tutti quelli con $\epsilon > E_F$ sono vuoti ($f=0$), dove $\mu(0) \equiv E_F$ è l'**Energia di Fermi**.

Per un gas 3D di $N$ elettroni liberi (spin $s=1/2$, degenerazione $g_s = 2$) in volume $V$, con densità degli stati $g(\epsilon) = \frac{V}{2\pi^2}\left(\frac{2m}{\hbar^2}\right)^{3/2}\sqrt{\epsilon}$:
$$N = \int_0^{E_F} g(\epsilon)\,d\epsilon \implies \boxed{E_F = \frac{\hbar^2}{2m}\left(3\pi^2 \frac{N}{V}\right)^{2/3}}$$
- **Temperatura di Fermi**: $T_F = E_F / k_B$. Nei metalli tipici (es. rame), $E_F \approx 7\,\text{eV} \implies T_F \approx 80\,000\,\text{K}$! Quindi a temperatura ambiente ($300\,\text{K} \ll T_F$) il gas di elettroni in un metallo è **fortemente degenere**.
- **Energia e Pressione di Degenerazione** a $T=0$:
  $$U_0 = \frac{3}{5}N E_F, \qquad P_0 = \frac{2}{3}\frac{U_0}{V} = \frac{2}{5}n E_F > 0$$
  Anche allo zero assoluto i fermioni esercitano un'enorme **pressione di degenerazione** (puramente dovuta a Pauli + Heisenberg), che impedisce il collasso gravitazionale delle **nane bianche** (limite di Chandrasekhar $M \approx 1.44\,M_\odot$) e delle **stelle di neutroni**.
- **Calore specifico elettronico** a $T \ll T_F$: solo gli elettroni entro una fascia $\sim k_B T$ attorno a $E_F$ possono eccitarsi, dando $C_V^{\text{el}} = \frac{\pi^2}{2} N k_B \left(\frac{T}{T_F}\right) \propto T$ (risolve il paradosso classico per cui gli elettroni non contribuivano con $\frac{3}{2}R$ al calore specifico dei metalli!).

---

## 3. Statistica di Bose-Einstein: Fotoni, Fononi e BEC

$$f_{\text{BE}}(\epsilon) = \frac{1}{e^{(\epsilon - \mu)/(k_B T)} - 1}$$

### 3.1 Gas di Fotoni (Radiazione di Corpo Nero e Legge di Planck)
I fotoni sono bosoni a massa nulla ($\epsilon = \hbar\omega = pc$, 2 polarizzazioni) il cui numero **non si conserva** (vengono emessi e assorbiti dalle pareti): minimizzando $F$, il loro potenziale chimico è identicamente **nullo** ($\mu = 0$).
Sostituendo $\mu = 0$ e la densità dei modi EM $g(\omega) = \frac{V\omega^2}{\pi^2 c^3}$, otteniamo la **Legge di Planck** per la densità spettrale di energia:
$$u(\omega, T) = \frac{\hbar}{\pi^2 c^3} \frac{\omega^3}{e^{\hbar\omega/(k_B T)} - 1}$$
Integrando su tutte le frequenze (usando $\int_0^\infty \frac{x^3}{e^x - 1}dx = \frac{\pi^4}{15}$) si deriva la **Legge di Stefan-Boltzmann**:
$$u(T) = \frac{4\sigma}{c}T^4, \qquad \sigma = \frac{\pi^2 k_B^4}{60\hbar^3 c^2} \approx 5.67\times 10^{-8}\,\text{W/(m}^2\text{K}^4\text{)}$$
e la pressione di radiazione $P = \frac{1}{3}u$. (In modo analogo, i **fononi** quantizzati nei solidi conducono al **Modello di Debye** con $C_V \propto T^3$ per $T \ll \Theta_D$).

### 3.2 Condensazione di Bose-Einstein (BEC)
Per un gas di $N$ bosoni massivi con numero conservato ($m > 0$, $\mu \le 0$ rispetto allo stato fondamentale $\epsilon_0 = 0$), il numero massimo di particelle che possono occupare gli stati eccitati ($\epsilon > 0$) si raggiunge quando $\mu \to 0^-$:
$$N_{\text{ecc, max}}(T) = \int_0^\infty \frac{g(\epsilon)}{e^{\beta\epsilon} - 1}\,d\epsilon = \frac{V}{\lambda_{\text{th}}^3}\,\zeta\left(\frac{3}{2}\right), \qquad \zeta(3/2) \approx 2.612$$
Al di sotto di una **Temperatura Critica $T_c$**, gli stati eccitati si saturano e una frazione macroscopica $N_0/N$ di bosoni "collassa" collettivamente nello stato fondamentale $\epsilon_0 = 0$, formando un **Condensato di Bose-Einstein (BEC)** (un'unica onda di materia macroscopica coerente):
$$T_c = \frac{2\pi\hbar^2}{m k_B}\left(\frac{N/V}{\zeta(3/2)}\right)^{2/3}, \qquad \frac{N_0(T)}{N} = 1 - \left(\frac{T}{T_c}\right)^{3/2} \quad (T < T_c)$$
Osservata sperimentalmente nel 1995 da Cornell, Wieman e Ketterle (Nobel 2001) in vapori ultrafreddi di $^{87}\text{Rb}$ e $^{23}\text{Na}$ a temperature dell'ordine dei nanokelvin ($n\text{K}$).
