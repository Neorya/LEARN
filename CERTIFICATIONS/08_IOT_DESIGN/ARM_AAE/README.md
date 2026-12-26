# Arm Accredited Engineer — AAE (Arm Architecture & Embedded Systems)

Corso di preparazione completo, autosufficiente e orientato all'esame per la certificazione **Arm Accredited Engineer (AAE)** con focus sull'architettura Arm Cortex-M (Armv7-M / Armv8-M) e Cortex-A (Armv8-A), programmazione embedded bare-metal/RTOS, sicurezza hardware (MPU, TrustZone-M), debug CoreSight e ottimizzazione energetica per sistemi IoT.

---

## Scheda Ufficiale dell'Esame

| Parametro | Dettaglio |
| :--- | :--- |
| **Nome Certificazione** | Arm Accredited Engineer (AAE) — Arm Architecture & Embedded Systems |
| **Codice Esame** | `AAE-ARM` (traccia Cortex-M / Embedded Architecture & Software) |
| **Ente Certificatore** | Arm Ltd. (erogato tramite Pearson VUE / Arm Education) |
| **Durata** | 120 minuti (2 ore) |
| **Numero Domande / Formato** | 70 domande a scelta multipla (Single/Multiple Choice) e scenari tecnici di analisi codice/registri/memory map |
| **Passing Score** | 70% (49/70 risposte corrette) |
| **Prerequisiti Consigliati** | Conoscenza solida di C/Assembly, architetture microcontrollori 32-bit, toolchain GCC/Clang o Arm Compiler 6 |
| **Validità** | Permanente sulla specifica versione del syllabus (raccomandato aggiornamento su Armv8.1-M / Helium) |
| **Risorse Correlate** | [Mock Exam con Soluzioni](./exam_prep/MOCK_EXAM_CON_SOLUZIONI.md) \| [Study Guide PDF](./ARM_AAE_Study_Guide.pdf) |

---

## Domini Ufficiali d'Esame e Blueprint

| # | Dominio | Peso % | Modulo di Studio |
| :-: | :--- | :-: | :--- |
| **1** | **Architettura Arm & Famiglie Cortex** (Armv7-M/Armv8-M Cortex-M0+/M4/M33 vs Armv8-A Cortex-A, registri, pipeline, Thumb/Thumb-2) | **20%** | [01_architettura_arm_famiglie_cortex.md](./docs/01_architettura_arm_famiglie_cortex.md) |
| **2** | **Eccezioni, Interrupt & NVIC** (Vector Table, priority grouping, tail-chaining, late arrival, SysTick, Fault handlers) | **20%** | [02_eccezioni_interrupt_nvic.md](./docs/02_eccezioni_interrupt_nvic.md) |
| **3** | **Memoria, Cache, MPU & TrustZone-M** (Memory Map, endianness, barriere DMB/DSB/ISB, MPU, SAU/IDAU, Secure Gateway SG) | **20%** | [03_memoria_cache_mpu_trustzone.md](./docs/03_memoria_cache_mpu_trustzone.md) |
| **4** | **Software Development, CMSIS, Boot Sequence & ABI** (AAPCS, startup, linker script, CMSIS-Core/DSP/RTOS2, volatile/atomic/DMA) | **20%** | [04_software_cmsis_boot_abi.md](./docs/04_software_cmsis_boot_abi.md) |
| **5** | **Debug, Trace, Low-Power & Ottimizzazione** (SWD/JTAG, CoreSight ITM/ETM/DWT, WFI/WFE, Sleep/DeepSleep, profiling IoT) | **20%** | [05_debug_trace_low_power_ottimizzazione.md](./docs/05_debug_trace_low_power_ottimizzazione.md) |

---

## Laboratori Pratici (`labs/`)

Tutti i laboratori sono progettati per essere eseguiti localmente in `/tmp/` utilizzando la toolchain standard `arm-none-eabi-gcc`, `binutils` (`objdump`, `readelf`, `size`, `nm`) e `qemu-system-arm` / GDB (con comandi riproducibili e output attesi verificabili).

1. **[Lab 01 — Boot Sequence, Linker Script & CMSIS su Cortex-M](./labs/lab01_boot_linker_cmsis_cortexm/README.md)**
   - Compilazione bare-metal di un firmware Cortex-M4/M33, analisi Vector Table, relocazione `.data`, azzeramento `.bss`, verifica AAPCS e ispezione ELF con `arm-none-eabi-readelf` / `objdump`.
2. **[Lab 02 — NVIC Priority Grouping, Fault Analysis & MPU Protection](./labs/lab02_nvic_fault_analysis_mpu/README.md)**
   - Configurazione `PRIGROUP` in `AIRCR`, simulazione e decodifica di `HardFault` / `MemManage` / `UsageFault` tramite `CFSR`, `HFSR`, `MMFAR`, stack frame dump (`R0-R3, R12, LR, PC, xPSR`) e configurazione regioni MPU.
3. **[Lab 03 — TrustZone-M, CoreSight DWT Profiling & Low-Power WFI/WFE](./labs/lab03_trustzone_dwt_low_power_profiling/README.md)**
   - Compilazione CMSE (`-mcmse`) con Secure Gateway (`SG`) e veneer `.gnu.sgstubs`, profiling deterministico in cicli di clock via `DWT->CYCCNT` e analisi configurazione `SCR` (`SLEEPDEEP`, `SLEEPONEXIT`) per IoT.

---

## Preparazione all'Esame

- **Simulazione d'esame completa (20 scenari ad alta difficoltà + soluzioni commentate):** [exam_prep/MOCK_EXAM_CON_SOLUZIONI.md](./exam_prep/MOCK_EXAM_CON_SOLUZIONI.md)
- **Guida di studio stampabile in PDF (LaTeX):** [ARM_AAE_Study_Guide.pdf](./ARM_AAE_Study_Guide.pdf) (sorgente in [src_pdf/study_guide.tex](./src_pdf/study_guide.tex))

---

## Piano di Studio Consigliato (5 Settimane)

| Settimana | Obiettivo Principale | Attività Chiave |
| :---: | :--- | :--- |
| **Settimana 1** | Fondamentali ISA & Registri | Studiare Modulo 01; memorizzare registri bancati `MSP`/`PSP`, bit di `xPSR`, differenze Cortex-M0+/M4/M33 vs Cortex-A (Exception Levels EL0-EL3). |
| **Settimana 2** | Eccezioni, NVIC & Faults | Studiare Modulo 02; eseguire Lab 02; padroneggiare `EXC_RETURN`, stack frame hardware, `AIRCR.PRIGROUP`, `PRIMASK`/`BASEPRI`/`FAULTMASK` e decodifica `CFSR`. |
| **Settimana 3** | Memoria, Barriere, MPU & TrustZone-M | Studiare Modulo 03; distinguere `DMB`/`DSB`/`ISB`, tipi di memoria (Normal/Device/Strongly-Ordered), regioni MPU (Armv7-M vs Armv8-M) e SAU/IDAU + `SG`. |
| **Settimana 4** | ABI, Linker, CMSIS & Concorrenza | Studiare Modulo 04; eseguire Lab 01; analizzare file `.ld`, startup `.s`, convenzioni AAPCS (`R0-R3` caller-saved, `R4-R11` callee-saved, allineamento stack 8-byte), `LDREX`/`STREX` e DMA coherency. |
| **Settimana 5** | Debug, Low-Power & Simulazione | Studiare Modulo 05; eseguire Lab 03; completare il Mock Exam in condizioni temporizzate (<= 35 min per 20 domande) e ripassare la Study Guide PDF. |

### Strategia per il Giorno dell'Esame
1. **Attenzione ai numeri di priorità NVIC:** su Arm Cortex-M, un numero di priorità **più basso** indica una priorità **più alta** (es. priorità `0` preempta priorità `3`).
2. **Distingui sempre Armv7-M da Armv8-M:** l'MPU in Armv7-M richiede dimensioni potenza di 2 e allineamento alla dimensione (con 8 sub-region disable bit); in Armv8-M usa indirizzi `RBAR`/`RLAR` allineati a 32 byte senza vincolo di potenza di 2 e senza overlap consentito.
3. **Bit 0 del PC / Vector Table (Thumb bit):** tutti gli indirizzi di funzione e handler nella Vector Table Cortex-M devono avere il bit `[0] = 1` (indirizzo dispari) per indicare stato Thumb; un salto a indirizzo pari genera `UsageFault` (`INVSTATE`).
4. **Barriere di memoria:** ricorda la regola d'oro — `DMB` ordina gli accessi in memoria, `DSB` attende il completamento degli accessi prima di eseguire l'istruzione successiva, `ISB` svuota la pipeline (obbligatoria dopo modifica di `CONTROL`, `MPU`, `VTOR`, `CPSID`/`MSR` critici).

---

<!-- UNIVERSITY_LECTURES_START -->
## 🎓 Lezioni Universitarie (Dispense LaTeX→PDF & Slide Beamer 16:9)

Ogni capitolo del corso dispone di **Dispensa Universitaria PDF** e **Slide Beamer 16:9 PDF** (con sorgenti `.tex` in `lezioni/<capitolo>/src_latex/`):

| Lez. | Argomento | Appunti MD | Dispensa PDF | Slide Beamer 16:9 |
| :---: | :--- | :---: | :---: | :---: |
| **01** | 01 — Architettura Arm & Famiglie Cortex | [MD](./docs/01_architettura_arm_famiglie_cortex.md) | [Dispensa PDF](./lezioni/01_architettura_arm_famiglie_cortex/dispensa_01_architettura_arm_famiglie_cortex.pdf) | [Slide PDF](./lezioni/01_architettura_arm_famiglie_cortex/slide_01_architettura_arm_famiglie_cortex.pdf) |
| **02** | 02 — Eccezioni, Interrupt & NVIC | [MD](./docs/02_eccezioni_interrupt_nvic.md) | [Dispensa PDF](./lezioni/02_eccezioni_interrupt_nvic/dispensa_02_eccezioni_interrupt_nvic.pdf) | [Slide PDF](./lezioni/02_eccezioni_interrupt_nvic/slide_02_eccezioni_interrupt_nvic.pdf) |
| **03** | 03 — Memoria, Cache, MPU & TrustZone-M | [MD](./docs/03_memoria_cache_mpu_trustzone.md) | [Dispensa PDF](./lezioni/03_memoria_cache_mpu_trustzone/dispensa_03_memoria_cache_mpu_trustzone.pdf) | [Slide PDF](./lezioni/03_memoria_cache_mpu_trustzone/slide_03_memoria_cache_mpu_trustzone.pdf) |
| **04** | 04 — Software Development, CMSIS, Boot Sequence & ABI | [MD](./docs/04_software_cmsis_boot_abi.md) | [Dispensa PDF](./lezioni/04_software_cmsis_boot_abi/dispensa_04_software_cmsis_boot_abi.pdf) | [Slide PDF](./lezioni/04_software_cmsis_boot_abi/slide_04_software_cmsis_boot_abi.pdf) |
| **05** | 05 — Debug, Trace, Low-Power & Ottimizzazione | [MD](./docs/05_debug_trace_low_power_ottimizzazione.md) | [Dispensa PDF](./lezioni/05_debug_trace_low_power_ottimizzazione/dispensa_05_debug_trace_low_power_ottimizzazione.pdf) | [Slide PDF](./lezioni/05_debug_trace_low_power_ottimizzazione/slide_05_debug_trace_low_power_ottimizzazione.pdf) |
<!-- UNIVERSITY_LECTURES_END -->
