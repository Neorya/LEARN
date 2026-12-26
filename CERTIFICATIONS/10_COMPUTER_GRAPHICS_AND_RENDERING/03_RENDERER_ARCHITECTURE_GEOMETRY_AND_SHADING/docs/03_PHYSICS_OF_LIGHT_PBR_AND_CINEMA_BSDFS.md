# 03 — Physics of Light, PBR BRDF, Disney/OpenPBR & IBL

Il Physically Based Rendering (PBR) sostituisce modelli empirici (Phong/Blinn-Phong) con equazioni basate sulla fisica ottica, garantendo che i materiali reagiscano in modo coerente sotto **qualsiasi** condizione di illuminazione (interni, esterni, HDRI, luci d'area) sia nei motori real-time (UE5, Frostbite, Unity) sia nei renderer cinematografici (RenderMan, Arnold, Cycles).

---

## 1. Radiometria e Fotometria

Per scrivere shader fisicamente corretti, bisogna distinguere esattamente le grandezze radiometriche (energia fisica) da quelle fotometriche (percezione dell'occhio umano):

| Grandezza Radiometrica | Simbolo | Unità SI | Definizione | Equivalente Fotometrico |
|---|---|---|---|---|
| **Radiant Energy** | $Q$ | $\text{J}$ (Joule) | Energia totale dei fotoni | Luminous Energy ($\text{lm}\cdot\text{s}$) |
| **Radiant Flux (Power)** | $\Phi$ | $\text{W}$ (Watt) | $\Phi = dQ / dt$ (energia al secondo) | Luminous Flux ($\text{lm}$, Lumen) |
| **Radiant Intensity** | $I$ | $\text{W}\cdot\text{sr}^{-1}$ | $I = d\Phi / d\omega$ (flusso per angolo solido) | Luminous Intensity ($\text{cd}$, Candela) |
| **Irradiance** | $E$ | $\text{W}\cdot\text{m}^{-2}$ | $E = d\Phi / dA$ (flusso incidente per area) | Illuminance ($\text{lx}$, Lux) |
| **Radiance** | $L$ | $\text{W}\cdot\text{sr}^{-1}\cdot\text{m}^{-2}$ | $L = \frac{d^2\Phi}{d\omega\, dA \cos\theta}$ | Luminance ($\text{cd}\cdot\text{m}^{-2}$, Nit) |

La **Radiance** $L(\mathbf{x}, \omega)$ è la grandezza fondamentale del rendering perché è **invariante lungo un raggio nel vuoto**: ciò che un sensore (o un pixel della camera) misura è proporzionale alla radianza.

---

## 2. BRDF e Teoria Microfacet (Cook-Torrance GGX)

Una **BRDF** (*Bidirectional Reflectance Distribution Function*) $f_r(\mathbf{x}, \omega_i, \omega_o)$ esprime il rapporto tra la radianza riflessa in direzione $\omega_o$ (vista $\mathbf{v}$) e l'irradianza differenziale incidente da $\omega_i$ (luce $\mathbf{l}$):
$$f_r(\omega_i, \omega_o) = \frac{dL_o(\omega_o)}{dE_i(\omega_i)} = \frac{dL_o(\omega_o)}{L_i(\omega_i)(\mathbf{n} \cdot \omega_i)\,d\omega_i}$$

Una BRDF fisicamente plausibile deve soddisfare 3 proprietà:
1. **Positività:** $f_r(\omega_i, \omega_o) \ge 0$
2. **Reciprocità di Helmholtz:** $f_r(\omega_i, \omega_o) = f_r(\omega_o, \omega_i)$
3. **Conservazione dell'energia:** $\forall \omega_o, \; \int_{\Omega^+} f_r(\omega_i, \omega_o) (\mathbf{n} \cdot \omega_i)\, d\omega_i \le 1$

### 2.1 Modello Cook-Torrance Microfacet
Una superficie reale è modellata come un insieme statistico di **micro-specchi (microfacets)** orientati attorno alla normale macroscopica $\mathbf{n}$. Solo i microfacet la cui normale coincide con il **vettore half-way** $\mathbf{h} = \frac{\mathbf{v} + \mathbf{l}}{\|\mathbf{v} + \mathbf{l}\|}$ riflettono la luce da $\mathbf{l}$ verso $\mathbf{v}$:

$$f_{\text{spec}}(\mathbf{l}, \mathbf{v}) = \frac{D(\mathbf{h})\, G_2(\mathbf{l}, \mathbf{v}, \mathbf{h})\, F(\mathbf{v}, \mathbf{h})}{4\,(\mathbf{n} \cdot \mathbf{l})(\mathbf{n} \cdot \mathbf{v})}$$

#### 1. Normal Distribution Function (NDF) — GGX / Trowbridge-Reitz
Usata universalmente in giochi AAA e cinema perché possiede una "coda" speculare lunga e naturale (a differenza di Beckmann/Blinn-Phong). Con $\alpha = \text{roughness}^2$ (rimappatura percettiva Disney):

$$D_{\text{GGX}}(\mathbf{h}) = \frac{\alpha^2}{\pi \left( (\mathbf{n} \cdot \mathbf{h})^2 (\alpha^2 - 1) + 1 \right)^2}$$

#### 2. Geometry Function (Masking-Shadowing) — Smith Height-Correlated $G_2$
Calcola la frazione di microfacet visibili sia dalla luce (non in ombra) sia dalla camera (non mascherati). La formulazione **Height-Correlated** di Heitz (2014) è più accurata della separabile $G_1(\mathbf{l})G_1(\mathbf{v})$:

$$G_2(\mathbf{l}, \mathbf{v}) = \frac{1}{1 + \Lambda(\mathbf{l}) + \Lambda(\mathbf{v})}, \qquad \Lambda(\mathbf{w}) = \frac{-1 + \sqrt{1 + \alpha^2 \tan^2 \theta_w}}{2}$$

In forma ottimizzata per shader, il termine **Visibility** $V(\mathbf{l}, \mathbf{v}) = \frac{G_2(\mathbf{l}, \mathbf{v})}{4(\mathbf{n}\cdot\mathbf{l})(\mathbf{n}\cdot\mathbf{v})}$ elimina la divisione per zero e semplifica la BRDF a $f_{\text{spec}} = D \cdot V \cdot F$:

$$V_{\text{SmithGGX}}(\mathbf{l}, \mathbf{v}) = \frac{0.5}{(\mathbf{n}\cdot\mathbf{l})\sqrt{(\mathbf{n}\cdot\mathbf{v})^2(1-\alpha^2)+\alpha^2} + (\mathbf{n}\cdot\mathbf{v})\sqrt{(\mathbf{n}\cdot\mathbf{l})^2(1-\alpha^2)+\alpha^2}}$$

#### 3. Fresnel — Approssimazione di Schlick
Descrive la frazione di luce riflessa in funzione dell'angolo di incidenza $\theta_d = \arccos(\mathbf{v} \cdot \mathbf{h})$:

$$F_{\text{Schlick}}(\mathbf{v}, \mathbf{h}, F_0) = F_0 + (1 - F_0)(1 - (\mathbf{v} \cdot \mathbf{h}))^5$$

- **Dielettrici** (plastica, legno, pietra, acqua, pelle): $F_0$ è **acromatico** (grigio) e molto basso, tipicamente $F_0 \approx 0.04$ (corrispondente a IOR $n \approx 1.5$, tramite $F_0 = \left(\frac{n-1}{n+1}\right)^2$).
- **Conduttori (Metalli)** (oro, rame, ferro, alluminio): nessun diffuse ($k_d = 0$), ma $F_0$ è **alto e cromatico** (es. Oro: `(1.00, 0.71, 0.29)`, Rame: `(0.95, 0.64, 0.54)`).
- Nel workflow **Metallic-Roughness**: `F0 = mix(vec3(0.04), baseColor, metallic)`.

### 2.2 Multi-Scattering Energy Compensation (Kulla-Conty / Turquin)
La BRDF Cook-Torrance classica considera solo **single-scattering** (un solo rimbalzo tra i microfacet). A roughness elevata ($\alpha \to 1$), i fotoni che rimbalzano più volte tra le micro-cavità vengono persi, rendendo i metalli ruvidi **innaturalmente scuri**!
La compensazione di **Turquin (2019)** aggiunge un fattore moltiplicativo a costo quasi zero utilizzando l'albedo direzionale $E(\mu_o)$ già presente nella LUT dell'IBL:

$$f_{\text{spec, multi}}(\mathbf{l}, \mathbf{v}) = f_{\text{spec, single}}(\mathbf{l}, \mathbf{v}) \cdot \left(1 + F_0 \left(\frac{1}{E(\mathbf{n}\cdot\mathbf{v})} - 1\right)\right)$$

```glsl
// Shader GLSL PBR GGX Completo (Single + Multi-Scattering)
float D_GGX(float NoH, float a2) {
    float d = (NoH * a2 - NoH) * NoH + 1.0;
    return a2 / (3.14159265 * d * d);
}

float V_SmithGGXCorrelated(float NoV, float NoL, float a2) {
    float GGXV = NoL * sqrt(NoV * NoV * (1.0 - a2) + a2);
    float GGXL = NoV * sqrt(NoL * NoL * (1.0 - a2) + a2);
    return 0.5 / max(GGXV + GGXL, 1e-5);
}

vec3 F_Schlick(float VoH, vec3 F0) {
    float f = pow(1.0 - VoH, 5.0);
    return F0 + (1.0 - F0) * f;
}
```

---

## 3. Disney Principled BSDF & OpenPBR (Cinema, Pixar, Blender, UE5 Substrate)

Nel 2012 Brent Burley (Walt Disney Animation Studios, *Wreck-It Ralph*) introdusse il **Principled BSDF** per unificare shading artistico e fisica. Nel 2023–2024 l'**Academy Software Foundation (ASWF)**, Autodesk, Adobe, Pixar e MaterialX hanno standardizzato il suo successore: **OpenPBR Surface** (usato in Arnold, RenderMan, Blender 4+, MaterialX, USD).

### Architettura a Strati (Layered Material Model) di OpenPBR
OpenPBR modella un materiale come una pila fisica di strati dove ogni strato superiore attenua la luce che raggiunge gli strati sottostanti tramite la propria trasmittanza $(1 - F_{\text{layer}})$:

```mermaid
flowchart TD
    A[Fuzz / Sheen Layer - Microfibre, Velluto, Polvere] --> B[Coat Layer - Clearcoat Dielettrico, Vernice Auto, Acqua]
    B --> C[Base Layer: Mix Metallic vs Dielectric]
    C --> D[Conductor - Metallo F0 + F82-tint Gulbrandsen]
    C --> E[Dielectric Specular + Base Substrate]
    E --> F[Opaque Diffuse Oren-Nayar / Subsurface / Translucent Glass]
```

### Lobi Avanzati Chiave
1. **Diffuse Avanzato (Burley / Oren-Nayar):** A differenza del Lambertiano piatto $c/\pi$, i materiali ruvidi (gesso, argilla, tessuti) mostrano **retro-riflessione** agli angoli radenti (fattore `roughness` sul diffuse).
2. **Clearcoat (Doppio Lobo Speculare):** Uno strato dielettrico trasparente (es. vernice d'auto, legno laccato, pelle bagnata) con propria `coat_roughness`, `coat_ior` (default 1.5) e normale separata. La luce che entra nel substrato viene attenuata da $(1 - F_{\text{coat}})$ e la roughness del substrato aumenta leggermente per rifrazione.
3. **Anisotropy (GGX Anisotropo):** Per metallo spazzolato, seta, capelli o vinile. Usa due roughness distinte $(\alpha_t, \alpha_b)$ lungo i vettori Tangente $\mathbf{t}$ e Bitangente $\mathbf{b}$:
   $$D_{\text{GGX, aniso}}(\mathbf{h}) = \frac{1}{\pi \alpha_t \alpha_b \left( \frac{(\mathbf{h}\cdot\mathbf{t})^2}{\alpha_t^2} + \frac{(\mathbf{h}\cdot\mathbf{b})^2}{\alpha_b^2} + (\mathbf{h}\cdot\mathbf{n})^2 \right)^2}$$
4. **Sheen / Fuzz (Charlie NDF / Zeltner LTC):** Modella micro-fibre verticali su velluto, raso, tessuti e polvere tramite una distribuzione con picco agli angoli radenti (*grazing angles*), invece di un lobo speculare standard.
5. **Subsurface Scattering (SSS):** Per pelle, cera, marmo, foglie; approssimato in real-time con *Separable SSS* o *Burley Normalized Diffusion* in screen-space, e in cinema con *Random-Walk SSS* (path tracing volumetrico dentro la mesh).

---

## 4. Image-Based Lighting (IBL) — Split-Sum Approximation

Per illuminare una superficie PBR con una mappa ambientale HDR (cubemap / HDRI) a 60 FPS senza lanciare centinaia di raggi per pixel, Brian Karis (Epic Games / UE4, SIGGRAPH 2013) ha introdotto la **Split-Sum Approximation**.

L'integrale speculare:
$$L_o(\mathbf{v}) = \int_{\Omega^+} L_i(\mathbf{l}) f_{\text{spec}}(\mathbf{l}, \mathbf{v}) (\mathbf{n} \cdot \mathbf{l})\, d\omega_i$$
viene spezzato nel prodotto di **due integrali pre-calcolabili separatamente**:

$$L_o(\mathbf{v}) \approx \underbrace{\left( \frac{1}{N} \sum_{k=1}^{N} L_i(\mathbf{l}_k) \right)}_{\text{1. Pre-Filtered Env Map}} \cdot \underbrace{\left( F_0 \int_{\Omega^+} \frac{f(\mathbf{l},\mathbf{v})}{F}(1 - (1 - \mathbf{v}\cdot\mathbf{h})^5)(\mathbf{n}\cdot\mathbf{l})\,d\omega_i + \int_{\Omega^+} \frac{f(\mathbf{l},\mathbf{v})}{F}(1 - \mathbf{v}\cdot\mathbf{h})^5(\mathbf{n}\cdot\mathbf{l})\,d\omega_i \right)}_{\text{2. 2D BRDF Integration LUT: } F_0 \cdot \text{scale} + \text{bias}}$$

1. **Pre-Filtered Environment Map (Mipmap Cubemap):** Ogni mip level $m$ memorizza la convoluzione della cubemap HDR con il lobo GGX a roughness crescente (assumendo $\mathbf{v} = \mathbf{n} = \mathbf{r}$, approssimazione isotropa).
2. **BRDF Integration LUT (Texture 2D `RG16F`, 512x512):** Dipende solo da $(\mathbf{n}\cdot\mathbf{v}, \text{roughness})$, è **indipendente dall'ambiente** e viene calcolata una sola volta all'avvio dell'engine!
3. **Diffuse IBL (Irradiance Map / Spherical Harmonics L2):** La componente diffusa è a bassissima frequenza e può essere compressa in soli **9 coefficienti RGB (3 bande SH L2 = 27 float)** per sonda di illuminazione, con valutazione in 10 istruzioni ALU!

```glsl
// Valutazione IBL Speculare + Multi-Scattering in runtime
vec3 R = reflect(-V, N);
vec3 prefilteredColor = textureLod(prefilterMap, R, roughness * MAX_REFLECTION_LOD).rgb;
vec2 envBRDF = texture(brdfLUT, vec2(max(dot(N, V), 0.0), roughness)).rg;

// Single-scattering: F0 * envBRDF.x + envBRDF.y
// Multi-scattering energy compensation (Fdez-Aguera 2019):
vec3 FssEss = F0 * envBRDF.x + envBRDF.y;
float Ems = 1.0 - (envBRDF.x + envBRDF.y);
vec3 Favg = F0 + (1.0 - F0) / 21.0;
vec3 FmsEms = Ems * FssEss * Favg / (1.0 - Favg * Ems);
vec3 specularIBL = prefilteredColor * (FssEss + FmsEms);
```
