# Capitolo 02: Game Feel, Juice, Controlli e Feedback

## 1. Che cos'è il Game Feel?

Definito in modo rigoroso da Steve Swink (*Game Feel: A Game Designer's Guide to Virtual Sensation*, 2008), il **Game Feel** è la sensazione cinestetica tattile che si prova manipolando un oggetto digitale in tempo reale. È il motivo per cui far saltare Mario in *Super Mario 64* o dashare in *Celeste* è divertente persino in una stanza vuota senza nemici né obiettivi.

Swink identifica **tre pilastri** che, intersecandosi, creano il Game Feel:

```mermaid
flowchart TD
    A["1. Real-Time Control\n(Controllo continuo, bassa latenza < 100ms)"] --> GF(("GAME FEEL"))
    B["2. Simulated Space\n(Collisioni fisiche, attrito, inerzia, gravità)"] --> GF
    C["3. Polish / Juice\n(Feedback visivo, sonoro, aptico, camera)"] --> GF
```

Se manca il controllo in tempo reale (es. gioco a turni), si parla di *Juice* e *UI Feel*, non di Game Feel cinestetico puro. Se manca lo spazio simulato (es. cursore del mouse sul desktop), manca la percezione di peso e materia.

---

## 2. Latenza, Frame Data e Psicologia della Risposta

L'essere umano percepisce la causalità immediata entro una finestra strettissima:
- **< 50 ms (1–3 frame a 60 FPS):** Percezione di risposta istantanea e "croccante" (*snappy*).
- **50–100 ms (3–6 frame a 60 FPS):** Accettabile per giochi con inerzia pesante (es. *Red Dead Redemption 2*, *Dark Souls*), ma già percepibile come "pesante" in un platformer o fighting game.
- **> 120 ms (> 7 frame a 60 FPS):** Il sistema viene percepito come rotto, "gommoso" o *sluggish*.

### 2.1 Anatomia del Frame Data (Azioni e Combattimento)

Ogni azione discreta (un pugno, una spadata, una schivata) si divide in **tre fasi temporali** misurate in frame (tipicamente a 60 FPS, dove $1 \text{ frame} \approx 16.67\text{ ms}$):

| Fase | Significato | Ruolo nel Game Feel |
| :--- | :--- | :--- |
| **Startup (Anticipation)** | Frame tra la pressione del tasto e il momento in cui l'azione diventa efficace. | Comunica il **peso** dell'arma e offre **telegraphing** leggibile (sia al giocatore che all'avversario). |
| **Active** | Frame in cui la hitbox è attiva o l'invulnerabilità (i-frames) è in corso. | Determina la finestra di impatto effettivo. |
| **Recovery (Follow-through)** | Frame dopo la fine dell'effetto prima di poter agire di nuovo. | Introduce **impegno e rischio** (*commitment*). Un attacco pesante ha recovery lunga, rendendolo punibile se va a vuoto. |

> **Cancel Windows:** Nei giochi d'azione reattivi (*Devil May Cry*, *Hades*, *Hollow Knight*), i frame finali di Recovery possono spesso essere **cancellati** (*animation cancel*) tramite una schivata o un salto, restituendo controllo immediato senza sacrificare la sensazione di peso.

---

## 3. Tecniche di "Perdono" dell'Input (Player Forgiveness)

I giocatori umani non sono precisi al singolo millisecondo. I migliori giochi applicano micro-aiuti invisibili che fanno sentire il giocatore più abile e i controlli "giusti" anziché letterali.

### 3.1 Coyote Time (Grace Period)
Permette al giocatore di eseguire un salto per un brevissimo intervallo (**80–120 ms**, ovvero 5–7 frame a 60 FPS) *dopo* aver camminato oltre il bordo di una piattaforma. Senza Coyote Time, premere salto 2 frame dopo aver lasciato il bordo fa cadere il personaggio nel vuoto, generando frustrazione percepita come "il tasto non ha funzionato".

### 3.2 Input Buffering
Registra la pressione di un tasto (es. Salto o Attacco) per **100–150 ms** prima che il personaggio possa effettivamente eseguire l'azione (es. mentre sta ancora atterrando o finendo un'animazione). Non appena la condizione diventa valida (tocca terra), l'azione parte al frame esatto 0.

### 3.3 Corner Correction & Ledge Forgiveness
- **Corner Correction (Head Bonk):** Se la testa del personaggio sfiora per pochi pixel l'angolo di una piattaforma durante un salto verticale, il motore sposta dolcemente il personaggio di lato anziché bloccarne lo slancio (*Celeste*, *Super Mario Bros.*).
- **Hitbox / Hurtbox Asimmetriche:** Nei giochi single-player action/bullet-hell, la *hurtbox* del giocatore è spesso **più piccola** dello sprite visibile (per evitare colpi percepiti come ingiusti), mentre la *hitbox* degli attacchi del giocatore è leggermente **più generosa**.

---

## 4. Fisica del Salto e Curve di Movimento

Una fisica realistica newtoniana ($g = 9.81\text{ m/s}^2$, parabola simmetrica) produce salti **galleggianti** (*floaty*) e poco reattivi nei videogiochi. I platformer di riferimento (*Mario*, *Celeste*, *Hollow Knight*) usano una fisica **intenzionalmente non realistica**.

### 4.1 Formula Parametrica del Salto (Design-Driven Physics)
Anziché calibrare a tentativi velocità iniziale $v_0$ e gravità $g$, il designer definisce direttamente **altezza massima del salto** $h$ (in metri o tile) e **tempo per raggiungere l'apice** $t_{\text{apex}}$ (in secondi). Da questi due parametri si derivano matematicamente $g$ e $v_0$:

$$g = \frac{2h}{t_{\text{apex}}^2} \qquad \text{e} \qquad v_0 = \frac{2h}{t_{\text{apex}}}$$

**Esempio concreto:** Vogliamo un salto alto $h = 4\text{ tile}$ ($4\text{ m}$) che raggiunga l'apice in $t_{\text{apex}} = 0.35\text{ s}$:
- $g = \frac{2 \times 4}{0.35^2} = \frac{8}{0.1225} \approx 65.3\text{ m/s}^2$ (oltre 6 volte la gravità terrestre!)
- $v_0 = \frac{2 \times 4}{0.35} \approx 22.86\text{ m/s}$

### 4.2 Quattro Modificatori Essenziali del Salto
1. **Gravità Asimmetrica (Fall Multiplier):** Durante la discesa ($v_y < 0$), si moltiplica la gravità per `1.5x–2.2x`. La caduta è più rapida della salita, eliminando l'effetto "luna" e dando peso all'atterraggio.
2. **Variable Jump Height (Jump Cut):** Se il giocatore rilascia il tasto Salto prima dell'apice, la velocità verticale viene moltiplicata per `0.4–0.5` (o la gravità viene aumentata di `2.5x`), consentendo salti bassi e precisi.
3. **Apex Hang Time (Anti-Gravity Apex):** Quando $|v_y| < \text{threshold}$ vicino all'apice, la gravità si riduce temporaneamente (es. `0.5x`) e l'accelerazione orizzontale aumenta leggermente, regalando una frazione di secondo extra per correggere l'atterraggio.
4. **Terminal Velocity (Clamp Caduta):** Si impone una velocità massima di caduta per garantire che il giocatore abbia sempre tempo di reagire e per evitare tunneling delle collisioni.

---

## 5. Juice: Amplificare il Feedback Sensoriale

Il termine **Juice** (reso celebre dal talk *"Juice It or Lose It"* di Martin Jonasson e Petri Purho) indica l'insieme di micro-reazioni visive, sonore e cinematiche non strettamente necessarie alle regole del gioco, ma fondamentali per renderlo vivo, tangibile e gratificante.

### 5.1 Gli Strumenti Principali del Juice

| Tecnica | Come Funziona | Impatto Percettivo |
| :--- | :--- | :--- |
| **Hitstop (Freeze Frames)** | Congela animazioni/fisica per **30–100 ms** (2–6 frame) al momento di un impatto pesante. | Comunica forza bruta e "massa" dell'impatto (*Street Fighter*, *Zelda: Wind Waker*, *Hollow Knight*). |
| **Screen Shake (Trauma-Based)** | Scuote la camera usando un valore `trauma` in $[0, 1]$ che decade linearmente nel tempo, applicando offset proporzionale a `trauma^2` o `trauma^3` con rumore Perlin. | Rende le esplosioni e i colpi fisicamente potenti. La curva quadratica/cubica rende i piccoli scossoni delicati e i grandi drammatici. |
| **Squash & Stretch** | Deformazione temporanea della scala (es. `(1.25, 0.75)` all'atterraggio, `(0.8, 1.25)` al decollo) con ritorno elastico tramite *lerp* o *spring*. | Principio classico dell'animazione Disney; rende i personaggi organici e reattivi. |
| **Hit Flash & Knockback** | Flash bianco puro (1–3 frame) sullo sprite/materiale del nemico colpito + spinta direzionale. | Conferma istantaneamente che il colpo è andato a segno anche nel caos visivo. |
| **Particelle Contestuali** | Sbuffi di polvere al salto/atterraggio/frenata, scintille su metallo, detriti persistenti. | Ancora il personaggio al mondo fisico (*grounding*). |
| **Audio Reattivo (Pitch/Layering)** | Variazione casuale del pitch ($\pm 5\%–10\%$) per suoni ripetuti (passi, spari) + layering (impatto basso + croccantezza alta + coda). | Evita l'effetto "mitragliatrice robotica" e rinforza il peso percepito. |
| **Rumble / Haptics** | Vibrazione differenziata su motore a bassa frequenza (urti pesanti) e alta frequenza (attrito, scivolate). | Coinvolge direttamente il senso tattile. |

### 5.2 Implementazione Concettuale dello Screen Shake Basato su Trauma

```python
# Pseudocodice agnostico per Screen Shake (modello Squirrel Eiserloh - GDC 2016)
class CameraShake:
    trauma = 0.0          # [0.0, 1.0]
    trauma_decay = 1.8    # Decadimento al secondo
    max_offset = 18.0     # Pixel massimi di spostamento
    max_roll = 0.05       # Radianti massimi di rotazione

    def add_trauma(self, amount):
        self.trauma = min(1.0, self.trauma + amount)

    def update(self, dt, time):
        if self.trauma > 0.0:
            self.trauma = max(0.0, self.trauma - self.trauma_decay * dt)
            shake = self.trauma ** 2  # Curva non lineare!
            offset_x = self.max_offset * shake * perlin_noise(seed=1, t=time * 25.0)
            offset_y = self.max_offset * shake * perlin_noise(seed=2, t=time * 25.0)
            rotation = self.max_roll * shake * perlin_noise(seed=3, t=time * 25.0)
            apply_camera_transform(offset_x, offset_y, rotation)
```

---

## 6. Camera Design

La camera è gli occhi del giocatore: una camera rigida incollata al centro del personaggio causa motion sickness, nasconde ciò che c'è davanti e genera movimenti verticali fastidiosi ad ogni salto.

### Tecniche Fondamentali di Camera 2D/3D
1. **Deadzone (Camera Window):** Un rettangolo centrale dentro cui il personaggio può muoversi liberamente senza spostare la camera; la camera si muove solo quando il personaggio spinge i bordi della deadzone.
2. **Lookahead (Anticipazione):** Sposta il punto focale leggermente davanti alla direzione in cui il personaggio guarda o corre, offrendo al giocatore più spazio visivo per reagire agli ostacoli in arrivo.
3. **Platform Snapping (Vertical Lock):** Nei platformer, la camera non segue ogni singolo salto verso l'alto, ma aggiorna la sua coordinata Y in modo morbido solo quando il personaggio **atterra** su una nuova quota o esce dalla deadzone verticale.
4. **Damping Esponenziale Frame-Rate Independent:** Per interpolare la camera verso il target senza dipendere dal frame rate, usare:
   $$\text{pos} = \text{lerp}\left(\text{pos}, \text{target}, 1 - e^{-\lambda \cdot \Delta t}\right)$$
   (usare `lerp(pos, target, 0.1)` direttamente varia al variare degli FPS!).

---

## 7. Anti-Pattern Comuni nel Game Feel e Juice

| Anti-Pattern | Descrizione del Problema | Soluzione Corretta |
| :--- | :--- | :--- |
| **Over-Juicing (Rumore Visivo)** | Screen shake eccessivo, flash continui e troppe particelle che oscurano hitbox e proiettili nemici. | Gerarchia visiva rigorosa: il gameplay (proiettili, nemici) ha sempre priorità sul juice. Fornire opzioni di accessibilità per ridurre/disattivare lo screen shake. |
| **Juice come Cerotto** | Aggiungere particelle e suoni sopra controlli lenti e fisica scadente sperando che "sembri divertente". | Validare il Game Feel in **greybox muto** prima di aggiungere qualsiasi elemento di juice. |
| **Input Non Reattivo per Estetica** | Prioritizzare animazioni realistiche lunghe (es. girarsi in 20 frame) rispetto alla risposta immediata dei controlli in un gioco action. | Compromesso controllato: avviare subito il movimento logico e raccordare l'animazione tramite blending rapido o cancel windows. |
| **Hitstop Applicato all'Input** | Ignorare gli input del giocatore durante i freeze frames di hitstop, causando "tasti mangiati". | Congelare animazione/fisica ma **continuare a bufferizzare gli input** durante l'hitstop. |

---

## 8. Checklist di Revisione del Capitolo
- [ ] Sai calcolare $g$ e $v_0$ a partire da altezza desiderata $h$ e tempo all'apice $t_{\text{apex}}$?
- [ ] Sai spiegare la differenza tra *Coyote Time* e *Input Buffering* e perché entrambi sono essenziali?
- [ ] Perché lo Screen Shake usa `trauma^2` o `trauma^3` anziché `trauma` lineare?
- [ ] Perché `lerp(a, b, 1 - exp(-lambda * dt))` è preferibile a `lerp(a, b, 0.1)`?
