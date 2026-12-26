# 04 — Software Development, CMSIS, Boot Sequence & ABI

> **Peso d'esame:** 20% | **Target:** AAPCS Calling Convention, Startup Code, Linker Script (`.text`/`.data`/`.bss`/stack/heap), CMSIS-Core/DSP/RTOS2, `volatile`, Atomics (`LDREX`/`STREX`) & DMA

---

## 1. AAPCS (Arm Architecture Procedure Call Standard)

L'**AAPCS** (parte dell'EABI Arm) garantisce l'interoperabilità tra codice compilato da toolchain diverse (GCC, Arm Compiler 6, IAR) e tra C e Assembly.

| Registri | Ruolo AAPCS | Preservazione | Note |
| :--- | :--- | :--- | :--- |
| **`R0 – R3`** | Primi 4 argomenti (word) / Valore di ritorno (`R0`, o `R0:R1` per 64-bit) | **Caller-saved** (scratch) | La funzione chiamata può modificarli liberamente. |
| **`R4 – R11`** | Variabili locali / registri persistenti | **Callee-saved** | La funzione chiamata **deve** fare `PUSH`/`POP` se li usa. |
| **`R12` (`IP`)** | Intra-Procedure-call scratch (es. veneer/trampoline del linker) | **Caller-saved** | Può essere corrotto dal linker su chiamate a lunga distanza. |
| **`R13` (`SP`)** | Stack Pointer (Full Descending: decrementa prima di scrivere) | **Callee-saved** | **Deve essere allineato a 8 byte** a ogni interfaccia pubblica! |
| **`R14` (`LR`)** | Return address salvato da `BL`/`BLX` | Salvato se non-leaf | Funzioni *leaf* (non chiamano altre funzioni) possono non pushare `LR`. |
| **`S0 – S15`** | Argomenti / return FPU (`-mfloat-abi=hard`) | **Caller-saved** | Con `-mfloat-abi=softfp`, i float passano in `R0-R3` ma usano istruzioni FPU! |
| **`S16 – S31`** | Registri FPU persistenti | **Callee-saved** | Salvati solo se la funzione li modifica. |

> **Trappola d'esame**: `-mfloat-abi=softfp` e `-mfloat-abi=hard` generano entrambi istruzioni FPU hardware (`VADD.F32`), ma sono **binariamente incompatibili** al link time! Con `softfp` i parametri `float` sono passati nei registri interi `R0-R3` (compatibile con librerie compilate soft), mentre con `hard` sono passati direttamente nei registri `S0-S15` (più veloce, meno copie `VMOV`).

---

## 2. Sequenza di Boot Cortex-M e Startup Code

Al rilascio del segnale hardware `RESET`:
1. La CPU legge la word all'indirizzo `0x0000_0000` (o `VTOR` iniziale) e la carica in **`MSP`**.
2. La CPU legge la word all'indirizzo `0x0000_0004` e la carica in **`PC`** (`Reset_Handler`, bit `[0]` = 1).
3. Esecuzione di **`Reset_Handler`** (tipicamente `startup_stm32xxxx.s` o `startup.c`):
   - **Copia `.data` da Flash (LMA) a SRAM (VMA):** le variabili globali/statiche *inizializzate* a valore non-zero risiedono in Flash (per sopravvivere al power-off) ma devono essere copiate in SRAM per essere modificabili a runtime.
   - **Azzeramento `.bss` in SRAM:** le variabili globali/statiche *non inizializzate* (o inizializzate a `0`) non occupano spazio in Flash; lo startup scrive `0` da `_sbss` a `_ebss`.
   - **`SystemInit()`:** configurazione clock (PLL), abilitazione FPU (`SCB->CPACR |= (0xF << 20)`), configurazione `VTOR`, cache/flash wait states.
   - **`__libc_init_array()`** (se C++): invocazione dei costruttori globali (`.init_array`).
   - Salto a **`main()`** (che in embedded non dovrebbe mai ritornare; in caso contrario entra in loop infinito).

---

## 3. Linker Script (`.ld`) e Sezioni ELF

Il linker script controlla il posizionamento esatto delle sezioni tra **LMA (Load Memory Address — Flash)** e **VMA (Virtual/Runtime Memory Address — SRAM)**.

```ld
MEMORY
{
  FLASH (rx)  : ORIGIN = 0x08000000, LENGTH = 512K
  SRAM  (rwx) : ORIGIN = 0x20000000, LENGTH = 128K
}

_estack = ORIGIN(SRAM) + LENGTH(SRAM); /* Top of Stack (Full Descending) */

SECTIONS
{
  .isr_vector : {
    . = ALIGN(4);
    KEEP(*(.isr_vector))   /* KEEP impedisce a --gc-sections di rimuoverla! */
    . = ALIGN(4);
  } > FLASH

  .text : {
    *(.text*)              /* Codice eseguibile */
    *(.rodata*)            /* Costanti const (rimangono in Flash!) */
    _etext = .;
  } > FLASH

  _sidata = LOADADDR(.data); /* LMA in Flash */
  .data : {
    _sdata = .;
    *(.data*)              /* Globali inizializzate: VMA in SRAM, LMA in Flash */
    _edata = .;
  } > SRAM AT > FLASH

  .bss (NOLOAD) : {
    _sbss = .;
    *(.bss*) *(COMMON)     /* Globali a zero: solo VMA in SRAM */
    _ebss = .;
  } > SRAM
}
```

### Analisi Dimensioni Memoria con `arm-none-eabi-size`

```bash
arm-none-eabi-size firmware.elf
#    text    data     bss     dec     hex filename
#   24512    1024    8192   33728    83c0 firmware.elf
```
- **Occupazione Flash (ROM)** = `text + data` = `24512 + 1024 = 25536` byte (`.data` è salvata in Flash per il boot!).
- **Occupazione SRAM (RAM statica)** = `data + bss` = `1024 + 8192 = 9216` byte (+ Stack + Heap a runtime).

> **Trappola d'esame**: Se nel linker script si dimentica `KEEP(*(.isr_vector))` e si compila con `-ffunction-sections -fdata-sections -Wl,--gc-sections`, il linker elimina silenziosamente la Vector Table perché nessuna funzione C la referenzia direttamente, rendendo il firmware non avviabile!

---

## 4. Ecosistema CMSIS (Common Microcontroller Software Interface Standard)

CMSIS è lo standard open-source Arm che garantisce portabilità del software tra oltre 10.000 MCU Cortex-M di vendor diversi:

| Componente | Scopo Principale | API / Header Chiave |
| :--- | :--- | :--- |
| **CMSIS-Core (M)** | Astrazione registri core (NVIC, SCB, SysTick, MPU, FPU), intrinsics portabili (`__DMB`, `__WFI`, `__disable_irq`), `SystemCoreClock`. | `core_cm4.h`, `core_cm33.h`, `cmsis_gcc.h` |
| **CMSIS-DSP** | Oltre 60 funzioni matematiche ottimizzate in SIMD/FPU (FFT, filtri FIR/IIR, matrici, PID, statistiche, Q15/Q31/F32). | `arm_math.h` (`arm_fir_f32`, `arm_cfft_f32`) |
| **CMSIS-RTOS2** | API RTOS standard indipendente dal kernel (implementata da Keil RTX5, FreeRTOS wrapper, Zephyr). | `cmsis_os2.h` (`osThreadNew`, `osMessageQueuePut`) |
| **CMSIS-NN** | Kernel neurali ottimizzati (int8/int16) per TinyML/Edge AI su Cortex-M (SIMD / Helium MVE). | `arm_nnfunctions.h` |
| **CMSIS-Driver** | Interfaccia standard per periferiche (SPI, I2C, UART, Ethernet, Flash) disaccoppiata dal middleware. | `Driver_USART.h`, `Driver_SPI.h` |

---

## 5. `volatile`, Operazioni Atomiche (`LDREX`/`STREX`) e DMA

### Quando serve `volatile` (e cosa NON fa!)
`volatile` impedisce al compilatore di ottimizzare (cachare in registro o eliminare) letture e scritture di una variabile. È **obbligatorio** per:
1. Registri memory-mapped di periferiche (`#define GPIOA_IDR (*(volatile uint32_t *)0x40020010U)`).
2. Variabili globali modificate da una ISR e lette nel `main()` (es. `volatile uint8_t rx_ready;`).
3. Variabili condivise modificate da un altro thread/DMA (insieme a opportune barriere/sync).

**Cosa `volatile` NON garantisce:**
- NON rende atomica una operazione Read-Modify-Write (`counter++` su Arm è comunque 3 istruzioni: `LDR`, `ADD`, `STR` — può essere interrotta da una ISR!).
- NON inserisce barriere hardware (`DMB`/`DSB`) contro il riordinamento della CPU/bus!

### Operazioni Atomiche Lock-Free: `LDREX` / `STREX` (Armv7-M / Armv8-M)

Su Cortex-M3/M4/M7/M33 (non su M0+!), le operazioni atomiche lock-free usano il **Local Exclusive Monitor** hardware:
```c
uint32_t atomic_increment(volatile uint32_t *addr) {
    uint32_t val, status;
    do {
        val = __LDREXW(addr);         // Carica valore e imposta Exclusive Monitor
        val++;
        status = __STREXW(val, addr); // Scrive SOLO se monitor ancora esclusivo
    } while (status != 0U);           // 0 = successo, 1 = fallito (interrotto!) -> retry
    __DMB();
    return val;
}
```
Se un'eccezione o un altro master invalida il monitor (il ritorno da eccezione esegue implicitamente `CLREX`), `STREX` fallisce senza scrivere in memoria e ritorna `1`, ripetendo il ciclo. Su **Cortex-M0+** (privo di `LDREX`/`STREX`), le sezioni critiche atomiche richiedono `PRIMASK` (`__disable_irq()` / `__enable_irq()`).
