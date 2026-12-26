# Capitolo 4 — Controllo, Meccatronica, Fotonica, Acustica/DSP e Biofisica

## 4.1 Teoria del Controllo, Meccatronica e Robotica

### Sistemi Dinamici LTI, Trasformata di Laplace e Stabilità
Un sistema lineare tempo-invariante (LTI) continuo descritto da una ODE lineare può essere portato nel dominio della frequenza complessa $s = \sigma + j\omega$ tramite la **Trasformata di Laplace**:

$$X(s) = \mathcal{L}\{x(t)\} = \int_0^\infty x(t) e^{-st}\, dt$$

La **Funzione di Trasferimento** è il rapporto $G(s) = \frac{Y(s)}{U(s)}$ (a condizioni iniziali nulle). Un sistema è **BIBO-stabile** se e solo se tutti i **poli** (radici del denominatore di $G(s)$) giacciono nel semipiano sinistro aperto ($\text{Re}(p_i) < 0$), verificabile algebricamente con il criterio di **Routh-Hurwitz** o graficamente con i diagrammi di **Bode** (margine di fase e margine di guadagno) e **Nyquist**.

### Controllore PID (Proporzionale-Integrale-Derivativo)
In un anello di retroazione negativa con errore $e(t) = r(t) - y(t)$, la legge di controllo PID è:

$$u(t) = K_p\, e(t) + K_i \int_0^t e(\tau)\, d\tau + K_d \frac{de(t)}{dt} \iff C(s) = K_p + \frac{K_i}{s} + K_d s$$

| Termine | Effetto sulla Risposta | Rischi se Eccessivo |
| :--- | :--- | :--- |
| **Proporzionale ($K_p$)** | Riduce il tempo di salita e l'errore a regime | Aumenta la sovraelongazione (*overshoot*) e instabilità |
| **Integrale ($K_i$)** | Azzera l'errore a regime per ingressi a gradino | Rallenta la risposta, rischio di *integrator windup* |
| **Derivativo ($K_d$)** | Smorza le oscillazioni, anticipa l'errore | Amplifica il rumore ad alta frequenza dei sensori (richiede filtro passa-basso) |

La taratura può essere eseguita empiricamente (metodo di **Ziegler-Nichols**) o analiticamente tramite *pole placement*.

### Rappresentazione nello Spazio di Stato e Filtro di Kalman
Per sistemi multi-ingresso multi-uscita (MIMO, es. bracci robotici, droni), si usa la **forma nello spazio di stato**:

$$\dot{\mathbf{x}}(t) = \mathbf{A}\mathbf{x}(t) + \mathbf{B}\mathbf{u}(t), \qquad \mathbf{y}(t) = \mathbf{C}\mathbf{x}(t) + \mathbf{D}\mathbf{u}(t)$$

La controllabilità richiede $\text{rank}[\mathbf{B}, \mathbf{AB}, \dots, \mathbf{A}^{n-1}\mathbf{B}] = n$. Il controllore ottimo lineare-quadratico (**LQR**) minimizza $J = \int_0^\infty (\mathbf{x}^T\mathbf{Q}\mathbf{x} + \mathbf{u}^T\mathbf{R}\mathbf{u})\,dt$ mediante la retroazione $\mathbf{u} = -\mathbf{K}\mathbf{x}$.

#### Filtro di Kalman Discreto
Dato un sistema lineare affetto da rumore di processo $\mathbf{w}_k \sim \mathcal{N}(0, \mathbf{Q})$ e misure rumorose $\mathbf{z}_k = \mathbf{H}\mathbf{x}_k + \mathbf{v}_k$ con $\mathbf{v}_k \sim \mathcal{N}(0, \mathbf{R})$, il **Filtro di Kalman** è lo stimatore lineare ottimo a minima varianza (ciclo *Predict–Update*):

```mermaid
graph LR
    P["PREDICT: x̂_k|k-1 = F x̂_k-1 + B u_k,  P_k|k-1 = F P_k-1 F^T + Q"] --> U["UPDATE: K_k = P H^T (H P H^T + R)^-1"]
    U --> C["CORREZIONE: x̂_k = x̂_k|k-1 + K_k (z_k - H x̂_k|k-1),  P_k = (I - K_k H) P_k|k-1"]
    C --> P
```

---

## 4.2 Fotonica, Ottica Quantistica e Laser

### Coefficienti di Einstein e Principio del Laser
In un sistema atomico a due livelli ($E_2 - E_1 = h\nu$), Einstein (1917) identificò tre processi: assorbimento ($B_{12}$), emissione spontanea ($A_{21}$) ed **emissione stimolata** ($B_{21}$), nella quale un fotone incidente induce l'emissione di un secondo fotone identico in frequenza, fase, direzione e polarizzazione (**luce coerente**).

Per ottenere amplificazione ottica (guadagno $> 1$) occorre l'**inversione di popolazione** ($N_2 > N_1$), realizzabile solo in sistemi a 3 o 4 livelli tramite pompaggio ottico o elettrico, racchiusi in una **cavità risonante Fabry-Pérot** di lunghezza $L$ (modi longitudinali $\nu_m = m \frac{c}{2 n L}$, separati dal *Free Spectral Range* $\Delta\nu_{\text{FSR}} = \frac{c}{2nL}$).

### Fibre Ottiche e Radiometria
- **Fibre Ottiche**: guidano la luce tramite **riflessione interna totale** tra un nucleo (*core*, indice $n_1$) e un mantello (*cladding*, $n_2 < n_1$). L'**Apertura Numerica** è $\text{NA} = \sqrt{n_1^2 - n_2^2} = \sin\theta_{\max}$. Nelle fibre monomodali ($V = \frac{2\pi a}{\lambda}\text{NA} < 2.405$) si elimina la dispersione modale, raggiungendo attenuazioni minime di $0.2\text{ dB/km}$ a $\lambda = 1550\text{ nm}$.
- **Radiometria**: misura grandezze fisiche assolute della radiazione EM — Flusso radiante $\Phi$ [W], Irradianza $E = \frac{d\Phi}{dA}$ [$\text{W/m}^2$], **Radianza** $L = \frac{d^2\Phi}{dA_\perp d\Omega}$ [$\text{W}\cdot\text{m}^{-2}\cdot\text{sr}^{-1}$], fondamentale perché invariante lungo un raggio nel vuoto.

---

## 4.3 Acustica ed Elaborazione Numerica dei Segnali (DSP & FFT)

### Fisica Acustica
Le onde sonore nei fluidi sono onde longitudinali di pressione governate da $\nabla^2 p = \frac{1}{c_s^2}\frac{\partial^2 p}{\partial t^2}$ (in aria a $20^\circ\text{C}$, $c_s \approx 343\text{ m/s}$). L'impedenza acustica specifica è $Z = \rho c_s$. Il livello di pressione sonora si esprime in decibel:

$$L_p = 20 \log_{10}\left(\frac{p_{\text{rms}}}{p_0}\right)\text{ dB SPL}, \qquad p_0 = 20\ \mu\text{Pa}$$

### Campionamento e Trasformata di Fourier Veloce (FFT)
Per il **Teorema di Nyquist-Shannon**, un segnale a banda limitata $f_{\max}$ può essere ricostruito esattamente solo se campionato a frequenza $f_s > 2 f_{\max}$ (altrimenti si verifica *aliasing*).

La **Trasformata Discreta di Fourier (DFT)** di $N$ campioni $x[n]$ è:

$$X[k] = \sum_{n=0}^{N-1} x[n]\, e^{-j \frac{2\pi}{N} k n}, \qquad k = 0, \dots, N-1$$

Il calcolo diretto richiede $\mathcal{O}(N^2)$ operazioni; l'algoritmo **FFT di Cooley-Tukey** (divide-et-impera su $N = 2^m$) abbatte la complessità a **$\mathcal{O}(N \log_2 N)$**, rendendo possibile l'analisi spettrale, la convoluzione veloce e il filtraggio digitale (**FIR** sempre stabili a fase lineare; **IIR** ricorsivi ad alta selettività) in tempo reale.

---

## 4.4 Biofisica e Fisica Medica: MRI, TAC, PET e Radioterapia

| Modalità | Principio Fisico Fondamentale | Radiazione | Applicazione Clinica Principale |
| :--- | :--- | :---: | :--- |
| **MRI (Risonanza Magnetica)** | Precessione di Larmor degli spin protonici (${}^1\text{H}$) in campo magnetico $B_0$: $\omega_0 = \gamma B_0$ ($\gamma/(2\pi) \approx 42.58\text{ MHz/T}$). Eccitazione RF e rilassamento secondo le **equazioni di Bloch** ($T_1$ longitudinale, $T_2$ trasversale). Codifica spaziale tramite gradienti nel **k-space** e ricostruzione tramite **2D/3D IFFT**. | **Non ionizzante** (RF) | Tessuti molli, encefalo, colonna, fMRI |
| **TAC (Tomografia Computerizzata)** | Attenuazione dei raggi X secondo la legge di **Beer-Lambert** $I = I_0 e^{-\int \mu(x,y)\,ds}$. Le proiezioni angolari formano la **Trasformata di Radon** (sinogramma), invertita tramite **Retroproiezione Filtrata (FBP)** o ricostruzione iterativa. | Ionizzante (Raggi X) | Ossa, torace, traumi, angiografia |
| **PET (Tomografia a Emissione di Positroni)** | Radiofarmaci $\beta^+$ (es. ${}^{18}\text{F}$-FDG). Il positrone si annichila con un elettrone emettendo **due fotoni $\gamma$ da $511\text{ keV}$ antiparalleli** ($180^\circ$) rilevati in coincidenza temporale lungo la *Line of Response* (LOR). | Ionizzante ($\gamma$ 511 keV) | Metabolismo oncologico, neurologia |
| **Radioterapia & Adroterapia** | Danno al DNA cellulare da radiazioni ionizzanti. Dose assorbita $D = \frac{dE}{dm}$ [Gray, $1\text{ Gy} = 1\text{ J/kg}$]; dose equivalente $H = w_R D$ [Sievert]. I protoni/ioni carbonio depositano l'energia nel **Picco di Bragg** a profondità precisa, risparmiando i tessuti sani circostanti. | Ionizzante (X, $e^-$, $p^+$, ${}^{12}\text{C}$) | Trattamento mirato dei tumori |

---

## 4.5 Collegamenti con Embedded/IoT e Computer Graphics

### Embedded / IoT
- **Robotica e Droni**: i microcontrollori eseguono loop PID a cascata (angolo $\to$ velocità angolare) e **Extended Kalman Filter (EKF)** per fondere accelerometro, giroscopio, magnetometro e GPS; i sensori **LiDAR / ToF** misurano il tempo di volo di impulsi laser IR per la mappatura SLAM; i DSP integrati (ARM CMSIS-DSP) eseguono FFT in tempo reale per il riconoscimento vocale e la diagnostica vibrazionale.

### Computer Graphics
- **Radiometria PBR**: i motori di rendering fisicamente basati lavorano direttamente in unità radiometriche (radianza $L$, irradianza $E$, BRDF) per simulare luci area, camere fotografiche e materiali realistici.
- **Imaging Medicale 3D e Audio Spaziale**: i volumi DICOM provenienti da TAC e MRI vengono renderizzati in GPU tramite *Volume Ray-Casting* o estrazione di isosuperfici (*Marching Cubes*); l'audio 3D nei motori di gioco usa convoluzioni FFT con funzioni di trasferimento binaurali (**HRTF**).
