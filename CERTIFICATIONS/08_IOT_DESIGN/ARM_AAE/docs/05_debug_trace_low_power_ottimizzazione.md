# 05 — Debug, Trace, Low-Power & Ottimizzazione

> **Peso d'esame:** 20% | **Target:** SWD vs JTAG, Architettura CoreSight (DAP, ITM, ETM, DWT, FPB, TPIU), `WFI`/`WFE`, Sleep/DeepSleep/SLEEPONEXIT, Profiling Cicli & Riduzione Consumi IoT

---

## 1. Interfacce di Debug Hardware: SWD vs JTAG

L'accesso esterno al core Cortex-M avviene tramite il **DAP (Debug Access Port)** di Arm CoreSight, che supporta due protocolli fisici alternativi:

| Caratteristica | **JTAG** (IEEE 1149.1) | **SWD** (Serial Wire Debug) |
| :--- | :--- | :--- |
| **Pin Richiesti** | **4 o 5 pin** (`TCK`, `TMS`, `TDI`, `TDO`, opz. `nTRST`) | **2 pin** (`SWCLK`, `SWDIO`) + opz. `SWO` (1 pin trace) |
| **Daisy-Chaining** | Sì (più chip in catena sullo stesso bus) | Multidrop solo in SWDv2 (standard 1-to-1) |
| **Boundary Scan** | **Sì** (test PCB/saldature in produzione) | No |
| **Velocità & Affidabilità** | Buona, no parity check nativo | Alta (fino a 50 MHz), bit di parità e ACK integrati |
| **Uso Tipico IoT** | Schede multi-chip, test di fabbrica | **Standard de-facto su MCU Cortex-M** (risparmia GPIO!) |

### Avvio Sessione Debug con OpenOCD + GDB

```bash
# Avvio server OpenOCD su ST-Link via SWD per Cortex-M4
openocd -f interface/stlink.cfg -f transport/hla_swd.cfg -f target/stm32f4x.cfg

# In un altro terminale: connessione GDB client
arm-none-eabi-gdb firmware.elf \
  -ex "target extended-remote :3333" \
  -ex "monitor reset halt" \
  -ex "load" \
  -ex "break main" \
  -ex "continue"
```

---

## 2. Architettura Arm CoreSight: Debug & Trace Non-Intrusivo

```text
                       +-----------------------------+
                       |      Cortex-M Core          |
                       +--+-------+--------+------+--+
                          |       |        |      |
                     +----v--+ +--v---+ +--v--+ +-v---+
                     |  FPB  | | DWT  | | ITM | | ETM |
                     |(Break)| |(Watch|(Print)| |(Inst|
                     |       | |CycCnt| |SWO) | |Trace|
                     +-------+ +--+---+ +--+--+ +--+--+
                                  |        |       |
                                  +----+---+-------+
                                       |
                                 +-----v------+
                                 |    TPIU    | --> Pin SWO (1-pin) o TracePort (4-bit)
                                 +------------+
```

| Modulo CoreSight | Funzione Principale | Overhead CPU / Pin |
| :--- | :--- | :--- |
| **FPB** (Flash Patch & Breakpoint) | Breakpoint hardware in Flash (tipicamente 6-8 comparatori; il debug in RAM può usare anche l'istruzione software `BKPT #0`). | 0 cicli |
| **DWT** (Data Watchpoint & Trace) | **Watchpoint su indirizzi dati** (es. rileva chi corrompe una variabile!), contatore cicli **`CYCCNT` (32-bit)**, contatori CPI/Exception/Sleep, PC sampling. | 0 cicli |
| **ITM** (Instrumentation Trace Macrocell) | **`printf()` ad altissima velocità via SWO** su 32 canali stimolo (`ITM->PORT[0]..[31]`). Scrive 1 word in ~1-2 cicli contro millisecondi di una UART! | Minimo (1 pin `SWO`) |
| **ETM** (Embedded Trace Macrocell) | **Instruction Trace completo** (ricostruzione di ogni branch eseguito, code coverage, profiling post-mortem). Non sempre presente su MCU economiche. | 0 cicli (4-bit TracePort + CLK) |
| **TPIU** (Trace Port Interface Unit) | Formatta e serializza i flussi DWT/ITM/ETM verso l'esterno (`SWO` asincrono o TracePort parallelo). | — |

### Profiling Esatto al Ciclo di Clock con `DWT->CYCCNT`

```c
void dwt_init(void) {
    CoreDebug->DEMCR |= CoreDebug_DEMCR_TRCENA_Msk; // 1. Abilita blocco Trace
    DWT->CYCCNT = 0;                                // 2. Azzera contatore
    DWT->CTRL |= DWT_CTRL_CYCCNTENA_Msk;            // 3. Avvia contatore cicli
}

uint32_t start = DWT->CYCCNT;
run_fft_filter(samples, 256);
uint32_t cycles = DWT->CYCCNT - start; // Sicuro anche in caso di wrap-around uint32!
```

> **Trappola d'esame**: Se si abilita `DWT->CTRL.CYCCNTENA` **senza** prima impostare `CoreDebug->DEMCR.TRCENA = 1` (bit 24), il contatore `DWT->CYCCNT` rimane fermo a `0`! Inoltre, su Cortex-M7 è necessario sbloccare il registro `DWT->LAR = 0xC5ACCE55` prima di scrivere nei registri DWT.

---

## 3. Modalità Low-Power Cortex-M: `WFI`, `WFE` e `SCB->SCR`

La riduzione dei consumi nei nodi IoT a batteria si basa sul mantenere la CPU in stato di Sleep per il 95-99% del tempo (**Race-to-Sleep**).

### Registro `SCB->SCR` (System Control Register, `0xE000_ED10`)

- **Bit 2 `SLEEPDEEP`:**
  - `0` = **Sleep** (ferma solo il clock della CPU; SRAM, periferiche e NVIC restano attivi; risveglio in pochi cicli).
  - `1` = **DeepSleep** (segnala al power controller del SoC di spegnere PLL, Flash, oscillatori HF e/o domini di alimentazione: modalità Stop/Standby/Shutdown specifiche del vendor; risveglio in µs-ms).
- **Bit 1 `SLEEPONEXIT`:**
  - Se `1`, al ritorno dall'ultima ISR verso Thread Mode, la CPU rientra **automaticamente in Sleep** senza mai eseguire codice in Thread Mode (ideale per sistemi 100% interrupt-driven: evita unstacking/restacking e risparmia energia).
- **Bit 4 `SEVONPEND`:**
  - Se `1`, qualsiasi interrupt che diventa *pending* (anche se **disabilitato** in NVIC!) genera un evento hardware in grado di risvegliare la CPU da `WFE`.

### Confronto `WFI` vs `WFE`

| Caratteristica | **`WFI`** (Wait For Interrupt) | **`WFE`** (Wait For Event) |
| :--- | :--- | :--- |
| **Evento di Risveglio** | Interrupt abilitato (con priorità superiore a `BASEPRI` / `PRIMASK`), NMI, Reset, Debug. | **Event Register** (1-bit latch): settato da `SEV` (da altro core/software), pin `RXEV`, interrupt (o `SEVONPEND`), ritorno da eccezione. |
| **Comportamento se `PRIMASK = 1`** | **Si risveglia comunque** all'arrivo di un IRQ abilitato, ma **non entra nella ISR** finché `PRIMASK` non viene azzerato! (Pattern standard per sleep atomico senza race condition). | Se l'Event Register era già `1` prima di `WFE`, `WFE` lo **azzera e NON entra in sleep** (ritorna subito!). |
| **Uso Tipico** | Loop idle RTOS (`vApplicationIdleHook`), Sleep/DeepSleep standard. | Spinlock multi-core low-power, sincronizzazione veloce senza overhead ISR. |

### Pattern Anti-Race-Condition per Sleep Atomico con `WFI`

```c
__disable_irq();                 // PRIMASK = 1: impedisce esecuzione ISR
if (!event_pending) {            // Controllo atomico del flag
    __DSB();                     // Completa scritture pendenti prima di dormire
    __WFI();                     // Si risveglia su IRQ abilitato anche se PRIMASK=1!
}
__enable_irq();                  // Esegue ora la ISR che ha causato il risveglio
```

> **Trappola d'esame**: Un errore classico è credere che `CPSID i` (`PRIMASK = 1`) impedisca a `WFI` di risvegliarsi. **Falso!** `WFI` ignora `PRIMASK` per il risveglio (ma non ignora `NVIC->ISER`: l'IRQ deve essere abilitato in NVIC). Questo comportamento è intenzionale proprio per permettere il check-then-sleep atomico senza perdere interrupt arrivati tra il test `if (!event_pending)` e l'istruzione `WFI`.

---

## 4. Tecniche di Ottimizzazione Prestazioni & Energia per IoT

1. **Flag Compilatore GCC mirati:**
   - `-Os` (ottimizza dimensione Flash — riduce instruction fetch dalla Flash, spesso più efficiente energeticamente di `-O3` su MCU piccole!).
   - `-O2` / `-O3` su funzioni DSP critiche (`__attribute__((optimize("O3")))`).
   - `-flto` (Link-Time Optimization) + `-ffunction-sections -fdata-sections -Wl,--gc-sections`.
2. **Tipi di Dati Nativi a 32-bit:** usare `uint32_t` o `uint_fast8_t` per indici di loop e variabili locali su Cortex-M. Usare `uint8_t`/`uint16_t` come contatori di loop costringe spesso il compilatore a inserire istruzioni extra di sign/zero-extension (`UXTB`, `UXTH`).
3. **Race-to-Sleep vs Riduzione Frequenza:** se il consumo statico (leakage) domina o le periferiche devono restare accese durante l'elaborazione, conviene completare il calcolo alla massima velocità efficiente (usando DMA/DSP) e rientrare subito in DeepSleep.
4. **Disabilitazione Clock Periferiche & GPIO Floating:** disabilitare il clock di ogni periferica inutilizzata (clock gating) e configurare tutti i pin GPIO non usati in modalità **Analog Input** (disattiva lo Schmitt trigger di ingresso evitando correnti di shoot-through da pin flottanti).
5. **DMA + `SLEEPONEXIT`:** delegare acquisizioni ADC/SPI/UART al DMA mentre la CPU dorme in Sleep/Stop, svegliando il core solo al completamento del buffer (interrupt Half-Transfer / Transfer-Complete).
