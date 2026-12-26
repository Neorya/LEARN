# 02 — Eccezioni, Interrupt & NVIC

> **Peso d'esame:** 20% | **Target:** Vector Table, NVIC, Priority Grouping, Tail-Chaining, Late Arrival, SysTick, Fault Handlers

---

## 1. Modello delle Eccezioni Cortex-M e Vector Table

Su Cortex-M tutte le sorgenti asincrone (IRQ di periferiche) e sincrone (fault, SVC, SysTick) sono gestite in modo unificato dal **NVIC (Nested Vectored Interrupt Controller)**, strettamente accoppiato al core.

### Struttura della Vector Table (Offset da `VTOR`)

La Vector Table risiede di default all'indirizzo `0x0000_0000` al reset e può essere rilocata (es. in RAM o per un bootloader) tramite il registro `SCB->VTOR` (allineato a potenza di 2 >= dimensione tabella, minimo 128 byte su Armv7-M).

| Exc # | IRQ # | Nome Eccezione | Priorità | Tipo / Note |
| :---: | :---: | :--- | :---: | :--- |
| `0` | — | **Initial MSP** | — | Valore iniziale caricato in `SP` (`MSP`) al reset (**non** è codice!) |
| `1` | — | **Reset** | `-3` (fissa) | Entry point (`Reset_Handler`), bit `[0] = 1` |
| `2` | `-14` | **NMI** | `-2` (fissa) | Non-Maskable Interrupt (non mascherabile da `PRIMASK`/`FAULTMASK`) |
| `3` | `-13` | **HardFault** | `-1` (fissa) | Tutte le classi di fault se i fault configurabili sono disabilitati o escalati |
| `4` | `-12` | **MemManage** | Config. | Violazione MPU, fetch da regione XN (Execute Never) |
| `5` | `-11` | **BusFault** | Config. | Errore su bus AHB (fetch/data abort, accesso a periferica non clockata) |
| `6` | `-10` | **UsageFault** | Config. | Istruzione non definita, `INVSTATE`, divisione per 0, unaligned access |
| `7` | `-9` | **SecureFault** | Config. | Solo Armv8-M con TrustZone-M (violazione transizione S/NS) |
| `11` | `-5` | **SVCall** | Config. | Supervisor Call (`SVC #imm`) — system call RTOS |
| `14` | `-2` | **PendSV** | Config. | Pendable Service — usato dagli RTOS per il **context switch** (priorità più bassa) |
| `15` | `-1` | **SysTick** | Config. | Timer di sistema 24-bit integrato nel core (tick RTOS) |
| `16+` | `0..239` | **IRQ0..IRQ239** | Config. | Interrupt esterni di periferiche (fino a 240 su Armv7-M, 480 su Armv8-M) |

---

## 2. Sequenza Hardware di Ingresso e Uscita (Stacking & `EXC_RETURN`)

Uno dei punti di forza di Cortex-M è che **le ISR sono normali funzioni C** (`void TIM2_IRQHandler(void)`): l'hardware salva e ripristina automaticamente i registri caller-saved (AAPCS).

### Exception Entry (12 cicli su Cortex-M3/M4 senza FPU)

1. **Stacking:** l'hardware salva 8 registri (32 byte) sullo stack attivo (`MSP` o `PSP` in base a `CONTROL.SPSEL`):
   ```text
   Indirizzi alti
   +-------------------+
   | [Padding 4B opz.] |  <-- se SP non era allineato a 8-byte (xPSR bit[9] = 1)
   |       xPSR        |  SP + 0x1C
   |        PC         |  SP + 0x18  (Return Address)
   |        LR         |  SP + 0x14
   |        R12        |  SP + 0x10
   |        R3         |  SP + 0x0C
   |        R2         |  SP + 0x08
   |        R1         |  SP + 0x04
   |        R0         |  SP + 0x00  <-- Nuovo SP dopo stacking
   +-------------------+
   Indirizzi bassi
   ```
   *(Con FPU attiva e `CONTROL.FPCA = 1`, lo stack frame esteso include anche `S0-S15` e `FPSCR`, per 104 byte totali; con **Lazy Stacking** abilitato in `FPCCR.LSPEN`, lo spazio viene riservato ma il salvataggio effettivo avviene solo se la ISR usa davvero la FPU).*
2. **Vector Fetch:** in parallelo allo stacking (su bus separati I-Code/D-Code), la CPU legge l'indirizzo dell'handler dalla Vector Table.
3. **Aggiornamento Registri:**
   - `PC` = indirizzo dell'handler (bit `[0]` rimosso, `EPSR.T = 1`).
   - `IPSR` = numero dell'eccezione.
   - `SP` passa obbligatoriamente a `MSP` (Handler Mode).
   - `LR` viene caricato con un valore speciale chiamato **`EXC_RETURN`**.

### Valori Principali di `EXC_RETURN` (Armv7-M)

Quando l'handler esegue `BX LR` (o `POP {..., PC}`), la CPU riconosce i bit alti `0xFFFF_FFFx` e avvia l'**unstacking hardware**:

| Valore `EXC_RETURN` | Modalità di Ritorno | Stack Usato per Unstacking | Frame FPU |
| :--- | :--- | :--- | :---: |
| `0xFFFF_FFF1` | Handler Mode (eccezione annidata) | `MSP` | Basic (8 reg) |
| `0xFFFF_FFF9` | Thread Mode | `MSP` | Basic (8 reg) |
| `0xFFFF_FFFD` | Thread Mode | `PSP` | Basic (8 reg) |
| `0xFFFF_FFE1` / `E9` / `ED` | Come sopra (Handler/MSP/PSP) | `MSP` / `PSP` | Extended (FPU) |

---

## 3. NVIC Priority Grouping, Preemption e Subpriority

I registri di priorità NVIC (`NVIC->IP[n]`) sono a 8 bit, ma i produttori di silicio implementano solo gli `N` bit **più significativi** (es. STM32 implementa 4 bit `[7:4]` = 16 livelli `0..15`; i bit bassi `[3:0]` sono sempre letti `0` e ignorati in scrittura).

Il campo `PRIGROUP` (bit `[10:8]` di `SCB->AIRCR`, scrivibile solo con chiave `VECTKEY = 0x05FA` nei bit `[31:16]`) suddivide gli 8 bit di priorità in:
- **Group Priority (Preemption Priority):** determina se un'eccezione può interrompere (preempt) un'eccezione già in esecuzione.
- **Subpriority:** NON causa preemption; risolve solo i pareggi (tie-breaker) quando due eccezioni con la stessa Group Priority sono pending contemporaneamente. Se hanno anche stessa Subpriority, vince l'**Exception Number più basso**.

```c
// Configurazione CMSIS: 4 bit preemption (0..15), 0 bit subpriority
NVIC_SetPriorityGrouping(3); // PRIGROUP = 3 -> split [7:4] group, [3:0] sub
uint32_t encoded = NVIC_EncodePriority(NVIC_GetPriorityGrouping(), 2, 0);
NVIC_SetPriority(USART1_IRQn, encoded);
NVIC_EnableIRQ(USART1_IRQn);
```

### Mascheramento delle Eccezioni: `PRIMASK` vs `BASEPRI` vs `FAULTMASK`

| Registro | Istruzione Assembly / CMSIS | Effetto | Quando Usarlo |
| :--- | :--- | :--- | :--- |
| **`PRIMASK`** | `CPSID i` / `__disable_irq()` | Blocca tutte le eccezioni con priorità `>= 0` (lascia solo Reset, NMI, HardFault). | Sezioni critiche brevi bare-metal. |
| **`BASEPRI`** | `MSR BASEPRI, R0` / `__set_BASEPRI(val)` | Blocca eccezioni con priorità **numericamente >= `val`** (`0` = disabilitato). | **RTOS (es. FreeRTOS `configMAX_SYSCALL_INTERRUPT_PRIORITY`)**: blocca IRQ RTOS lasciando attive ISR hard real-time ad alta priorità! |
| **`FAULTMASK`** | `CPSID f` / `__disable_fault_irq()` | Blocca anche `HardFault` (lascia solo Reset e NMI). Si **auto-azzera** all'uscita dall'handler. | Fault handler di sistema per evitare escalation ricorsive. |

> **Trappola d'esame**: In `BASEPRI`, se `PRIGROUP` usa 4 bit MSB (`[7:4]`), scrivere `BASEPRI = 5` (senza shift a sinistra di 4 bit) scrive `0x05`, i cui 4 bit MSB sono `0x0`, quindi `BASEPRI` viene letto come `0` (**nessun interrupt mascherato!**). Bisogna sempre shiftare: `__set_BASEPRI(5 << (8 - __NVIC_PRIO_BITS))`.

---

## 4. Ottimizzazioni Hardware NVIC: Tail-Chaining e Late Arrival

```text
1. TAIL-CHAINING (ISR2 pending mentre ISR1 termina):
   [ISR1] --(6 cicli, NO unstack/restack)--> [ISR2] --(Unstack)--> [Thread]
   Risparmio: evita unstack (12 cicli) + stack (12 cicli) = 18 cicli risparmiati.

2. LATE ARRIVAL (IRQ_Hi arriva mentre IRQ_Lo sta facendo Stacking):
   IRQ_Lo arriva -> [Stacking 12 cicli] -> IRQ_Hi (prio maggiore) arriva al ciclo 5!
   CPU completa lo stacking già avviato, ma fa Vector Fetch di IRQ_Hi!
   [Stacking] -> [ISR_Hi] --(Tail-Chain 6 cicli)--> [ISR_Lo] -> [Unstack]
```

- **Pop Preemption:** se arriva un IRQ ad alta priorità durante l'unstacking di una ISR precedente, la CPU interrompe l'unstacking e passa direttamente al nuovo handler senza ri-salvare lo stato già presente sullo stack.

---

## 5. SysTick Timer

Timer down-counter a 24-bit integrato nel core Cortex-M (base address `0xE000_E010`), indipendente dal vendor del silicio:
- `SYST_CSR` (Control & Status): `ENABLE` (bit 0), `TICKINT` (bit 1), `CLKSOURCE` (bit 2: `1`=CPU clock, `0`=ref clock), `COUNTFLAG` (bit 16: `1` quando raggiunge 0, clear on read).
- `SYST_RVR` (Reload Value): valore a 24-bit (`0x000001`..`0xFFFFFF`). Per un tick ogni `N` cicli di clock, impostare `RVR = N - 1` (perché conta `RVR -> 0` e al ciclo successivo ricarica `RVR`).
- `SYST_CVR` (Current Value): scrivere **qualsiasi valore** azzera `CVR` e pulisce `COUNTFLAG`.

---

## 6. Fault Handlers e Analisi Post-Mortem

Di default al reset, `MemManage`, `BusFault` e `UsageFault` sono **disabilitati** in `SCB->SHCSR` (bit 16, 17, 18): qualsiasi errore viene quindi **escalato a `HardFault`**.

### Registri di Diagnostica SCB (`0xE000_ED28`)

- **`SCB->HFSR` (HardFault Status Register):**
  - Bit 30 `FORCED`: `1` se il HardFault è un'escalation da un fault configurabile (es. disabilitato o avvenuto in un handler con priorità uguale/maggiore).
  - Bit 1 `VECTTBL`: errore di bus durante la lettura della Vector Table.
- **`SCB->CFSR` (Configurable Fault Status Register, 32-bit):** composto da tre sottoregistri:
  - `MMFSR` (`[7:0]`): `IACCVIOL` (instruction fetch violation), `DACCVIOL` (data access violation), `MMARVALID` (bit 7 = `1` -> `SCB->MMFAR` contiene l'indirizzo esatto del fault).
  - `BFSR` (`[15:8]`): `IBUSERR`, `PRECISERR` (errore sincrono, `PC` sullo stack è l'istruzione colpevole, `BFARVALID` valido), `IMPRECISERR` (errore asincrono dovuto al write buffer: `PC` sullo stack può essere qualche istruzione più avanti! Per renderlo preciso in debug, impostare `SCB->ACTLR.DISDEFWBUF = 1`).
  - `UFSR` (`[31:16]`): `UNDEFINSTR`, `INVSTATE` (es. Thumb bit = 0), `INVPC` (`EXC_RETURN` invalido), `UNALIGNED`, `DIVBYZERO` (richiede `SCB->CCR.DIV_0_TRP = 1`).

### Snippet Reale: HardFault Trampoline per Estrarre lo Stack Frame

```c
__attribute__((naked)) void HardFault_Handler(void) {
    __asm volatile (
        "TST LR, #4            \n" // Bit 2 di EXC_RETURN: 0=MSP, 1=PSP
        "ITE EQ                \n"
        "MRSEQ R0, MSP         \n" // R0 = puntatore allo stack frame
        "MRSNE R0, PSP         \n"
        "B HardFault_Dump_C    \n" // Chiama handler C passando R0
    );
}
```

> **Trappola d'esame**: Un `IMPRECISERR` in `BFSR` significa che `BFARVALID` è **`0`** e il registro `SCB->BFAR` **non** contiene l'indirizzo del fault! Inoltre, i bit di stato in `CFSR` e `HFSR` sono **Write-1-to-Clear (W1C)**: per azzerarli bisogna scrivere `1` nei bit attivi (`SCB->CFSR = SCB->CFSR;`), non `0`.
