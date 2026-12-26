# 05 — Volumetric Rendering: Atmosphere, Nubis Clouds & Froxel Fog

Fumo, nebbia, fasci di luce (*god rays*), atmosfere planetarie e nuvole volumetriche non sono superfici opache ma **mezzi partecipanti (Participating Media)** in cui la luce viene assorbita e diffusa lungo l'intero cammino del raggio.

---

## 1. Equazione del Trasporto Radiativo (RTE), Beer-Lambert & Fase

Quando un raggio attraversa un mezzo partecipante di densità variabile, subisce 4 eventi fisici definiti da due coefficienti (in $\text{m}^{-1}$):
- **Absorption** $\sigma_a$: fotoni assorbiti e trasformati in calore.
- **Scattering** $\sigma_s$: fotoni deviati in altre direzioni (*out-scattering*) o provenienti da altre direzioni (*in-scattering*).
- **Extinction** $\sigma_t = \sigma_a + \sigma_s$ (e **Single-Scattering Albedo** $\rho = \sigma_s / \sigma_t \in [0, 1]$).

### 1.1 Legge di Beer-Lambert (Trasmittanza)
La frazione di luce che sopravvive dal punto $\mathbf{a}$ al punto $\mathbf{b}$ senza essere assorbita né deviata è la **Trasmittanza** $T(\mathbf{a}, \mathbf{b})$:

$$T(\mathbf{a}, \mathbf{b}) = \exp\left( - \int_a^b \sigma_t(\mathbf{x}(s))\, ds \right) = e^{-\tau}$$

dove $\tau = \int_a^b \sigma_t\, ds$ è la **profondità ottica** (*optical depth*).

### 1.2 Funzioni di Fase (Phase Functions)
La **Phase Function** $p(\theta)$ è l'equivalente volumetrico della BRDF: indica la probabilità che un fotone venga diffuso di un angolo $\theta$ ($\cos\theta = \omega_i \cdot \omega_o$), normalizzata su tutta la sfera ($\int_{4\pi} p(\omega)\, d\omega = 1$):

1. **Rayleigh Scattering** (molecole d'aria piccole rispetto a $\lambda$, responsabile del cielo azzurro e tramonti rossi, $\sigma_s \propto \lambda^{-4}$):
   $$p_{\text{Rayleigh}}(\theta) = \frac{3}{16\pi}\left(1 + \cos^2\theta\right)$$
2. **Henyey-Greenstein (HG)** (approssimazione standard per Mie scattering: aerosol, nebbia, nuvole, fumo) con parametro di anisotropia $g \in (-1, 1)$ ($g > 0$ forward scattering / *silver lining*, $g = 0$ isotropo, $g < 0$ back-scattering):
   $$p_{\text{HG}}(\theta, g) = \frac{1}{4\pi} \frac{1 - g^2}{\left(1 + g^2 - 2g\cos\theta\right)^{3/2}}$$
   *(In nuvole reali si usa spesso una **Dual-Lobe HG**: mix di un lobo forward forte $g_1 \approx 0.8$ per il silver lining e un lobo backward lieve $g_2 \approx -0.3$).*

### 1.3 Raymarching Volumetrico & Integrazione Analitica del Segmento
Integrando la radianza lungo passi discreti $\Delta s$ con $\sigma_t$ costante sul passo, invece dell'accumulo naive `L += T * S * ds` (che perde energia a passi grandi!), Frostbite/UE5 usano l'**integrazione analitica esatta sul segmento** (Sebastien Hillaire):

```glsl
// Integrazione analitica energy-conserving su un passo di lunghezza ds
float stepTransmittance = exp(-sigmaT * ds);
vec3 stepScattInt = (inScattering - inScattering * stepTransmittance) / max(sigmaT, 1e-6);
accumRadiance += transmittance * stepScattInt;
transmittance *= stepTransmittance;
```

---

## 2. Sky & Atmosphere — Sebastien Hillaire (UE5, EGSR 2020)

Per renderizzare un'atmosfera planetaria fisicamente accurata (da terra fino allo spazio, con transizioni giorno/tramonto/notte e scattering multiplo) in **< 0.3 ms**, Sebastien Hillaire (Epic Games / UE5) sostituisce le pesanti LUT 4D di Bruneton con **4 piccole LUT ricalcolate dinamicamente**:

```mermaid
flowchart LR
    A[1. Transmittance LUT 256x64] --> B[2. Multi-Scattering LUT 32x32]
    A --> C[3. Sky-View LUT 192x108]
    B --> C
    A --> D[4. Aerial Perspective Volume 32x32x32]
    B --> D
    C --> E[Fullscreen Sky Pass]
    D --> F[Fog & Atmospheric Perspective su Scena]
```

1. **Transmittance LUT (`256x64`):** Pre-calcola $T$ da qualsiasi altitudine $h$ e angolo zenitale $\theta$ fino al bordo superiore dell'atmosfera (includendo Rayleigh, Mie e assorbimento dell'Ozono che rende blu il cielo allo zenit durante il tramonto!).
2. **Multi-Scattering LUT (`32x32`):** Approssima tutti gli ordini di scattering multiplo ($2^\circ, 3^\circ, \dots, \infty$) tramite una serie geometrica $\Psi_{\text{ms}} = \frac{L_{2\text{nd}}}{1 - f_{\text{ms}}}$ integrata su una sfera isotropa.
3. **Sky-View LUT (`192x108` lat-long non lineare):** Concentra i texel vicino all'orizzonte (dove avvengono i gradienti più netti del tramonto). Il cielo sullo sfondo costa un singolo texture lookup!
4. **Aerial Perspective Volume (`32x32x32` Froxels):** Applica l'in-scattering atmosferico e la trasmittanza sulle montagne e gli edifici lontani in un unico lookup 3D.

---

## 3. Nubis Volumetric Clouds (Guerrilla Games / Decima Engine)

Sviluppato da Andrew Schneider per *Horizon Zero Dawn* e *Forbidden West* (SIGGRAPH 2015–2023), **Nubis** è lo standard de facto per nuvole volumetriche dinamiche nei giochi open-world:

### 3.1 Modellazione Procedurale della Densità (Perlin-Worley + Weather Map)
1. **Weather Map 2D (`RGB`):** Controlla su scala chilometrica `Coverage` (R), `Precipitation/Rain` (G) e `Cloud Type` (B: stratus, cumulus, cumulonimbus).
2. **Base Shape 3D Texture (`128^3 RGBA`):** Canale R = rumore **Perlin-Worley** (forme rigonfie a cavolfiore tipiche dei cumuli), canali G/B/A = FBM Worley a 3 frequenze per scolpire la base.
3. **Detail Erosion 3D Texture (`32^3 RGB`):** Rumore Worley ad alta frequenza sottratto ai bordi della nuvola per creare i riccioli sfilacciati dal vento.

### 3.2 Lighting delle Nuvole & Beer-Powder Effect
Nelle nuvole ($\rho \approx 1.0$, quasi zero assorbimento!), la luce rimbalza **decine di volte** (*multiple scattering*). Il solo Beer-Lambert renderebbe i bordi spessi delle nuvole troppo scuri e piatti.
**Approssimazioni di Produzione:**
1. **Multi-Scattering Octave Approximation (Wrenninge / Oz):** Somma $N = 3$–$4$ ottave di Beer-Lambert con attenuazione decrescente ($a^n$), estinzione ridotta ($b^n$) e fase più isotropa ($c^n$):
   $$L_{\text{ms}} = \sum_{n=0}^{N-1} a^n \exp\left(-b^n \tau\right) \, p_{\text{HG}}\left(\theta, \; g \cdot c^n\right)$$
2. **Beer-Powder Effect (Nubis):** Modella l'effetto "zucchero a velo" (i bordi spessi delle nuvole che guardano il sole appaiono scuri nelle rientranze e brillanti sui rilievi):
   $$\text{Powder}(\tau) = 1.0 - e^{-2\tau}, \qquad \text{Attenuation} = 2 \cdot e^{-\tau} \cdot \left(1 - e^{-2\tau}\right)$$
3. **Ottimizzazione Performance (Temporal Reprojection 4x4):** Si traccia solo **1 pixel su 16** per frame (griglia `4x4` con pattern Bayer/Blue Noise) e si ricostruisce l'immagine intera tramite riproiezione temporale, portando il costo a **~1.5 ms** in 4K!

---

## 4. Froxel Volumetric Fog (Frostbite / UE5 / Assassin's Creed)

Per renderizzare fasci di luce (*god rays*), fari d'auto nella nebbia e fumo locale a 60 FPS senza raymarching per pixel:

1. **Griglia 3D Froxel (`160 x 90 x 64`):** Allineata al frustum della camera con distribuzione esponenziale lungo Z (identica ai Cluster del Corso 03!).
2. **Pass 1 — Material & Density Injection (Compute):** Inietta la nebbia globale (altezza esponenziale + rumore 3D animato) e volumi locali (es. granate fumogene, nebbia attorno a un lago).
3. **Pass 2 — Light Injection & Temporal Reprojection (Compute):** Per ogni froxel, legge le luci dalla `ClusterLightGrid`, campiona le **Shadow Maps (CSM / Spot)** per ottenere i *god rays* volumetrici, valuta Henyey-Greenstein e miscela temporalmente (90–95% frame precedente) per eliminare il rumore e il dithering.
4. **Pass 3 — Front-to-Back Accumulation (Compute):** Un thread per colonna `(x, y)` marcia dalla slice `z = 0` a `z = 63` accumulando `inScattering` e `transmittance` con l'integrazione analitica del segmento, scrivendo una texture 3D finale (`RGBA16F`: `rgb = scatteredLight, a = transmittance`).
5. **Pass 4 — Applicazione (Costo: 1 Texture3D Lookup!):** Qualsiasi shader (Opachi Deferred, Trasparenti Forward, Particelle) fa **un solo** `texture(volumetricFog3D, vec3(uv, sliceZ))` e compone:
   $$\text{Color}_{\text{final}} = \text{Color}_{\text{surface}} \cdot \text{fog.a} + \text{fog.rgb}$$
