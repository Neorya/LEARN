# Mock Exam — Arm Accredited Engineer (AAE) con Soluzioni Commentate

- **Numero domande:** 20 (4 per ciascuno dei 5 domini ufficiali, inclusi scenari di analisi registri, codice C/Assembly e fault post-mortem)
- **Tempo consigliato:** 35 minuti
- **Soglia di superamento simulata:** 14/20 (70%)

---

## Dominio 1 — Architettura Arm & Famiglie Cortex (Domande 1–4)

### Domanda 1
Un task applicativo in esecuzione su un Arm Cortex-M4 in **Thread Mode Unprivileged** (`CONTROL.nPRIV = 1`, `CONTROL.SPSEL = 1`) esegue le seguenti istruzioni Assembly per ottenere temporaneamente privilegi di sistema e configurare una periferica nel PPB:
```armasm
MRS R0, CONTROL
BIC R0, R0, #1
MSR CONTROL, R0
ISB
```
Qual è il risultato architetturale di questa sequenza?

- **A)** Il core passa in Thread Mode Privileged (`nPRIV = 0`) dopo `ISB`.
- **B)** L'istruzione `MSR CONTROL, R0` genera immediatamente un `UsageFault`.
- **C)** La scrittura in `CONTROL` viene silenziosamente ignorata e il task resta Unprivileged.
- **D)** Il core genera un `HardFault` perché `CONTROL` è accessibile solo in Handler Mode.

> **Risposta Corretta: C**
> **Spiegazione:** Su architettura Armv7-M/Armv8-M, le scritture nei registri speciali privilegiati (`CONTROL`, `PRIMASK`, `BASEPRI`, `FAULTMASK`) eseguite da codice Unprivileged sono **RAZ/WI (Read-As-Zero / Writes Ignored)** e non generano fault. Per tornare Privileged occorre invocare `SVC` ed entrare in Handler Mode (sempre Privileged).
> - *A errata:* violerebbe il modello di sicurezza hardware se un task utente potesse auto-elevarsi.
> - *B e D errate:* `MSR` su `CONTROL` da Unprivileged non genera né `UsageFault` né `HardFault`.

---

### Domanda 2
Su un Cortex-M4 (Armv7E-M) viene eseguito un salto indiretto tramite puntatore a funzione `void (*fn)(void) = (void (*)(void))0x08001020; fn();` (indirizzo **pari**, bit `[0] = 0`). Assumendo tutti i fault configurabili abilitati in `SCB->SHCSR`, cosa accade?

- **A)** Il core commuta in stato ARM 32-bit ed esegue l'istruzione a `0x08001020`.
- **B)** Il core genera un `UsageFault` con bit `INVSTATE` impostato in `UFSR`.
- **C)** Il core maschera automaticamente il bit `[0]` a `1` ed esegue in stato Thumb.
- **D)** Il core genera un `BusFault` (`IBUSERR`) perché l'indirizzo non è allineato.

> **Risposta Corretta: B**
> **Spiegazione:** I core Cortex-M supportano **esclusivamente** lo stato Thumb/Thumb-2 (`EPSR.T` deve essere sempre `1`). Un'istruzione `BLX`/`BX` verso un indirizzo con bit `[0] = 0` tenta di azzerare `EPSR.T`, scatenando un **`UsageFault` (`UFSR.INVSTATE = 1`)**.
> - *A errata:* Cortex-M non ha lo stato ARM (A32) classico.
> - *C errata:* il bit `[0]` non viene forzato a `1` dall'hardware su `BX`/`BLX`.
> - *D errata:* `0x08001020` è allineato a 4 byte; non è un errore di bus.

---

### Domanda 3
Stai progettando un firmware per un nodo IoT che deve migrare da **Cortex-M4** a **Cortex-M0+** (Armv6-M) per ridurre il costo BOM. Quale delle seguenti funzionalità del firmware **NON** funzionerà su Cortex-M0+ e richiederà riscrittura?

- **A)** L'uso del timer `SysTick` e della modalità Thread con `PSP`.
- **B)** Le sezioni critiche basate su `PRIMASK` (`__disable_irq()`).
- **C)** Le sezioni critiche RTOS basate su `BASEPRI` e le operazioni lock-free `LDREX`/`STREX`.
- **D)** La Vector Table rilocata tramite `SCB->VTOR`.

> **Risposta Corretta: C**
> **Spiegazione:** **Armv6-M (Cortex-M0+)** non implementa né il registro `BASEPRI` (né `FAULTMASK`), né le istruzioni di accesso esclusivo `LDREX`/`STREX`, né i fault handler separati (`MemManage`/`BusFault`/`UsageFault`).
> - *A errata:* Cortex-M0+ supporta sia `SysTick` (opzionale ma quasi sempre presente) sia `MSP`/`PSP`.
> - *B errata:* `PRIMASK` è presente anche su Armv6-M.
> - *D errata:* `VTOR` è supportato (opzionalmente) su Cortex-M0+ (era assente solo sul vecchio Cortex-M0).

---

### Domanda 4
Confrontando **Armv8-A (Cortex-A53 in AArch64)** e **Armv8-M (Cortex-M33)**, quale affermazione è corretta riguardo a Exception Levels e gestione degli interrupt?

- **A)** Su Cortex-A53 (AArch64), l'hardware esegue automaticamente lo stacking di `X0-X7` all'ingresso di un `IRQ`, proprio come Cortex-M33 fa per `R0-R3`.
- **B)** Su Cortex-A53, `EL3` è il livello più privilegiato dedicato al Secure Monitor, mentre su Cortex-M33 lo stato Secure/Non-Secure è ortogonale a Handler/Thread Mode senza bisogno di un monitor software EL3.
- **C)** Sia Cortex-A53 che Cortex-M33 integrano il NVIC all'interno del core CPU.
- **D)** Su Cortex-A53 il registro `PC` è mappato su `X31` ed è scrivibile con `ADD X31, X31, #4`.

> **Risposta Corretta: B**
> **Spiegazione:** In Armv8-A esistono 4 Exception Level (`EL0` App, `EL1` OS, `EL2` Hypervisor, `EL3` Secure Monitor per switch S/NS via `SMC`). In Armv8-M (TrustZone-M), il passaggio S/NS avviene direttamente in hardware tramite `SG`/`BXNS`/`BLXNS` senza un livello EL3 dedicato.
> - *A errata:* Cortex-A **non** fa stacking automatico dei registri general-purpose su IRQ/FIQ (lo fa il prologo Assembly dell'OS).
> - *C errata:* Cortex-A usa il **GIC** esterno, non il NVIC.
> - *D errata:* in AArch64 il `PC` non è un registro general-purpose (`X31` è `SP` o `XZR` a seconda dell'istruzione).

---

## Dominio 2 — Eccezioni, Interrupt & NVIC (Domande 5–8)

### Domanda 5 (Scenario NVIC Priority Grouping)
Un MCU Cortex-M4 implementa **4 bit di priorità NVIC** (`[7:4]`). Il firmware imposta `SCB->AIRCR` con `PRIGROUP = 5` (split: bit `[7:6]` = 2 bit Group/Preemption, bit `[5:4]` = 2 bit Subpriority).
Sono configurati due interrupt:
- `TIM2_IRQ` (IRQ #28): Group = `1`, Subpriority = `2`
- `SPI1_IRQ` (IRQ #35): Group = `1`, Subpriority = `0`

Mentre `TIM2_IRQHandler` è **già in esecuzione**, scatta `SPI1_IRQ`. Cosa succede?

- **A)** `SPI1_IRQ` interrompe (preempt) immediatamente `TIM2_IRQHandler` perché ha Subpriority più bassa (`0 < 2`).
- **B)** `SPI1_IRQ` rimane **pending** fino al termine di `TIM2_IRQHandler`, poi viene eseguito tramite **Tail-Chaining**.
- **C)** `SPI1_IRQ` viene scartato perché ha la stessa Group Priority di `TIM2_IRQ`.
- **D)** `TIM2_IRQ` mantiene la precedenza perché ha IRQ number più basso (`28 < 35`), quindi `SPI1_IRQ` viene rimandato solo se entrambi sono attivi.

> **Risposta Corretta: B**
> **Spiegazione:** La **Subpriority NON causa mai preemption**! Poiché entrambi hanno Group Priority = `1`, `SPI1_IRQ` non può interrompere `TIM2_IRQHandler`; rimane in stato *pending* e, appena `TIM2_IRQHandler` termina, il NVIC esegue **Tail-Chaining** (6 cicli, senza unstack/restack) passando direttamente a `SPI1_IRQHandler`.
> - *A errata:* solo una Group Priority strettamente inferiore (`<`) causa preemption.
> - *C errata:* gli interrupt pending non vengono scartati.
> - *D errata:* l'IRQ number serve solo come tie-breaker quando Group **e** Subpriority sono uguali e arrivano insieme.

---

### Domanda 6 (Analisi Fault Post-Mortem)
Durante il debug di un crash su Cortex-M4, il firmware si ferma nel `HardFault_Handler`. Ispezionando i registri in GDB leggi:
- `LR = 0xFFFFFFFD`
- `SCB->HFSR = 0x40000000`
- `SCB->CFSR = 0x00000400`
- `SCB->BFAR = 0x40021000`

Quale diagnosi è corretta?

- **A)** Il fault è avvenuto in un task RTOS che usava `PSP`; è un `BusFault` **impreciso** (`IMPRECISERR`) escalato a `HardFault`, e il valore in `BFAR` **non** è affidabile (`BFARVALID = 0`).
- **B)** Il fault è avvenuto usando `MSP`; è un `BusFault` preciso all'indirizzo esatto `0x40021000`.
- **C)** Il fault è un `UsageFault` per divisione per zero escalato a `HardFault`.
- **D)** Il fault è una violazione MPU (`MemManage`) su stack `PSP`.

> **Risposta Corretta: A**
> **Spiegazione:**
> 1. `LR = 0xFFFFFFFD` -> bit `[2] = 1` indica che prima dell'eccezione la CPU era in Thread Mode usando **`PSP`**.
> 2. `HFSR = 0x40000000` -> bit 30 **`FORCED = 1`** (escalation da fault configurabile).
> 3. `CFSR = 0x00000400` -> byte `[15:8]` (`BFSR`) = `0x04` -> bit 2 di `BFSR` = **`IMPRECISERR`** (errore di bus asincrono da write buffer). Poiché il bit 7 di `BFSR` (`BFARVALID`) è **`0`**, `SCB->BFAR` contiene un valore stantio/non valido!
> - *B errata:* `0xFFFFFFFD` è `PSP`, non `MSP`, e `0x0400` è `IMPRECISERR`, non `PRECISERR` (`0x0200`).
> - *C e D errate:* `UFSR` è nei bit `[31:16]`, `MMFSR` nei bit `[7:0]`; entrambi sono `0`.

---

### Domanda 7
In un sistema RTOS basato su FreeRTOS su Cortex-M4 (4 bit di priorità NVIC `[7:4]`), `configMAX_SYSCALL_INTERRUPT_PRIORITY` corrisponde al livello logico `5`. Uno sviluppatore scrive `__set_BASEPRI(5);` per mascherare le ISR di livello `>= 5`. Quale bug critico ha introdotto?

- **A)** Maschera anche `NMI` e `HardFault`, bloccando il sistema.
- **B)** Non maschera **alcun** interrupt, perché i 4 bit bassi `[3:0]` sono ignorati dall'hardware e `BASEPRI` viene letto come `0`.
- **C)** Maschera solo gli interrupt con priorità `0..4`, lasciando attivi `5..15`.
- **D)** Genera un `UsageFault` perché `BASEPRI` accetta solo multipli di 16.

> **Risposta Corretta: B**
> **Spiegazione:** I bit implementati in NVIC e `BASEPRI` sono sempre allineati a sinistra (**MSB**, bit `[7:4]`). Scrivendo `5` (`0x05`), i bit `[7:4]` sono `0x0`, quindi l'hardware memorizza `0x00` che in `BASEPRI` significa **"mascheramento disabilitato"**. Il codice corretto è `__set_BASEPRI(5U << (8U - __NVIC_PRIO_BITS))` (`0x50`).
> - *A errata:* `BASEPRI` non può mai mascherare `NMI` o `HardFault`.
> - *C errata:* `BASEPRI` maschera priorità numericamente `>=` (cioè uguali o **meno** urgenti).
> - *D errata:* scrivere bit non implementati non genera fault, vengono semplicemente ignorati.

---

### Domanda 8
Un Cortex-M4 esegue a `72 MHz`. Vuoi configurare **SysTick** per generare un interrupt ogni **1 ms esatto** usando il clock CPU (`CLKSOURCE = 1`). Quale valore devi scrivere in `SysTick->LOAD` (`SYST_RVR`)?

- **A)** `72000`
- **B)** `71999`
- **C)** `72001`
- **D)** `72000000`

> **Risposta Corretta: B**
> **Spiegazione:** `SysTick` è un down-counter che conta da `LOAD` fino a `0` e impiega 1 ciclo extra per ricaricare `LOAD` quando transisce `0 -> LOAD`. Pertanto il periodo è `(LOAD + 1)` cicli. Per `72.000` cicli (1 ms a 72 MHz), `LOAD = 72000 - 1 = 71999`.
> - *A e C errate:* introdurrebbero un drift di +1 o +2 cicli ogni millisecondo.
> - *D errata:* supera il limite 24-bit (`0xFFFFFF = 16.777.215`) e corrisponderebbe a 1 secondo, non 1 ms.

---

## Dominio 3 — Memoria, Cache, MPU & TrustZone-M (Domande 9–12)

### Domanda 9
Un driver su **Cortex-M7** con **D-Cache Write-Back abilitata** prepara un pacchetto di 64 byte in un buffer SRAM (`tx_buf`, allineato a 32 byte) e poi scrive nel registro `DMA_CR` per avviare il trasferimento verso la periferica Ethernet. Sul filo escono però dati corrotti/vecchi. Qual è la causa e la correzione corretta?

- **A)** Manca `SCB_InvalidateDCache_by_Addr(tx_buf, 64)` prima di avviare il DMA.
- **B)** Manca `SCB_CleanDCache_by_Addr(tx_buf, 64)` (seguito da `__DSB()`) prima di avviare il DMA.
- **C)** Manca solo `__ISB()` dopo la scrittura in `tx_buf`.
- **D)** La D-Cache non influisce sul DMA perché il bus AXI mantiene automaticamente la coerenza su Cortex-M7.

> **Risposta Corretta: B**
> **Spiegazione:** Con D-Cache in **Write-Back**, i dati scritti dalla CPU restano nelle cache lines *dirty* e non sono ancora stati scritti nella SRAM fisica letta dal DMA. **`SCB_CleanDCache_by_Addr()`** forza il flush (write-back) in SRAM; `__DSB()` garantisce il completamento prima del trigger DMA.
> - *A errata:* `Invalidate` scarterebbe i dati appena scritti dalla CPU in cache, perdendoli! (`Invalidate` si usa in **RX**, prima che la CPU legga i dati scritti dal DMA).
> - *C errata:* `ISB` svuota solo la pipeline istruzioni, non la D-Cache.
> - *D errata:* Cortex-M7 non ha hardware cache coherency (ACP/ACE) con il DMA.

---

### Domanda 10
Quale differenza architetturale è **VERA** confrontando la configurazione della **MPU in Armv7-M (Cortex-M4)** rispetto a **Armv8-M (Cortex-M33)**?

- **A)** In Armv8-M le regioni MPU possono sovrapporsi e vince l'indice più alto, mentre in Armv7-M la sovrapposizione causa `MemManage`.
- **B)** In Armv8-M una regione MPU non richiede più una dimensione potenza di 2, usa `RBAR` + `RLAR` allineati a 32 byte, e la sovrapposizione tra regioni abilitate è **vietata** (genera `MemManage`).
- **C)** In Armv8-M sono state aggiunte 16 sub-regioni (`SRD`) per ogni regione MPU.
- **D)** In Armv7-M la MPU è sempre divisa in due banchi `MPU_S` e `MPU_NS`.

> **Risposta Corretta: B**
> **Spiegazione:** L'MPU di Armv8-M (PMSAv8) elimina il vincolo potenza-di-2 e le 8 sub-regioni introducendo il registro limite `MPU_RLAR` (granularità 32 byte) e la tabella attributi `MAIR0`/`MAIR1`; in cambio **vieta** l'overlap di regioni abilitate.
> - *A errata:* è esattamente l'opposto (l'overlap con priorità all'indice più alto era una regola di Armv7-M).
> - *C errata:* le sub-regioni `SRD` sono state **rimosse** in Armv8-M.
> - *D errata:* `MPU_S`/`MPU_NS` esistono solo in Armv8-M con TrustZone-M.

---

### Domanda 11
Su un **Cortex-M33 con TrustZone-M**, una funzione Secure marcata `__attribute__((cmse_nonsecure_entry))` accetta `uint8_t *out_buf` dal codice Non-Secure per copiarvi un token pubblico. Il codice Non-Secure malevolo passa come `out_buf` l'indirizzo di una variabile in **SRAM Secure**. Come deve difendersi il codice Secure?

- **A)** Non serve alcun controllo: l'hardware SAU blocca automaticamente il codice Secure dallo scrivere in SRAM Secure quando viene chiamato da NS.
- **B)** Deve validare il puntatore usando `cmse_check_address_range(out_buf, len, CMSE_NONSECURE | CMSE_MPU_READWRITE)` (basato sull'istruzione `TT`).
- **C)** Deve eseguire `BXNS` prima di scrivere nel buffer.
- **D)** Deve disabilitare la `SAU` prima di accedere al puntatore.

> **Risposta Corretta: B**
> **Spiegazione:** Una volta entrata in stato Secure (tramite `SG`), la CPU ha pieno accesso alla SRAM Secure! Senza validazione, il codice Secure scriverebbe nella propria memoria segreta su richiesta del chiamante NS (attacco **Confused Deputy**). `cmse_check_address_range()` usa l'istruzione hardware **`TT` (Test Target)** per verificare che l'intero range appartenga al mondo Non-Secure e sia scrivibile.
> - *A errata:* la CPU in stato Secure può sempre accedere a memoria Secure.
> - *C e D errate:* `BXNS` ritorna a NS, e disabilitare la SAU comprometterebbe l'intero isolamento.

---

### Domanda 12
Dopo aver modificato `SCB->VTOR` e abilitato la `MPU` (`MPU->CTRL = 5`), quali barriere architetturali Arm sono **obbligatorie** per garantire che le istruzioni successive vengano eseguite nel nuovo contesto di memoria?

- **A)** Solo `__DMB();`
- **B)** `__DSB();` seguito da `__ISB();`
- **C)** Solo `__ISB();`
- **D)** Nessuna barriera, perché il PPB (`0xE000_0000`) è Strongly-Ordered.

> **Risposta Corretta: B**
> **Spiegazione:** Anche se il PPB è Strongly-Ordered, la CPU potrebbe avere istruzioni già in pipeline (fetch/decode) caricate con i vecchi permessi MPU/VTOR. **`__DSB()`** assicura il completamento della scrittura di sistema e **`__ISB()`** svuota la pipeline forzando il re-fetch con la nuova configurazione MPU/VTOR.
> - *A errata:* `DMB` non svuota la pipeline e non attende il completamento sincrono.
> - *C errata:* `ISB` da solo non garantisce che la scrittura precedente sia stata completata prima del flush.
> - *D errata:* Strongly-Ordered ordina gli accessi sul bus, ma non svuota la pipeline istruzioni della CPU.

---

## Dominio 4 — Software Development, CMSIS, Boot Sequence & ABI (Domande 13–16)

### Domanda 13
Analizza l'output di `arm-none-eabi-size` per un firmware Cortex-M4:
```text
   text    data     bss     dec     hex filename
  48000    2048   12000   62048    f260 app.elf
```
Quanta **Flash (ROM)** e quanta **SRAM statica** (esclusi Stack e Heap) occupa questo firmware?

- **A)** Flash = `48000 B`, SRAM = `14048 B`
- **B)** Flash = `50048 B`, SRAM = `14048 B`
- **C)** Flash = `50048 B`, SRAM = `12000 B`
- **D)** Flash = `62048 B`, SRAM = `14048 B`

> **Risposta Corretta: B**
> **Spiegazione:**
> - **Flash** = `text + data` = `48000 + 2048 = 50048 B` (i valori iniziali di `.data` sono memorizzati in Flash all'LMA e copiati in SRAM al boot).
> - **SRAM statica** = `data + bss` = `2048 + 12000 = 14048 B`.
> - *A errata:* dimentica `.data` in Flash.
> - *C errata:* dimentica `.data` in SRAM.
> - *D errata:* `.bss` (`NOBITS`) non occupa spazio in Flash.

---

### Domanda 14
Secondo lo standard **AAPCS (Arm EABI)**, quali registri deve salvare sullo stack (prologo `PUSH`) una funzione C non-leaf che utilizza internamente i registri `R0, R1, R4, R5, R12` e chiama un'altra funzione?

- **A)** `R0, R1, R4, R5, R12, LR`
- **B)** `R4, R5, LR` (più un registro dummy/padding es. `R3` o `R6` per mantenere l'**allineamento stack a 8 byte**!)
- **C)** Solo `R0, R1, R12`
- **D)** Nessun registro, perché l'hardware Cortex-M fa lo stacking automatico ad ogni `BL`.

> **Risposta Corretta: B**
> **Spiegazione:** In AAPCS, `R0-R3` e `R12` sono **caller-saved** (la funzione chiamata può sovrascriverli liberamente), mentre `R4-R11` sono **callee-saved**. Essendo una funzione *non-leaf*, deve salvare anche `LR`. Poiché `R4, R5, LR` sono 3 registri (12 byte), il compilatore aggiunge un 4° registro (es. `PUSH {R3, R4, R5, LR}` = 16 byte) per rispettare il vincolo AAPCS di **allineamento `SP` a 8 byte** sulle chiamate pubbliche.
> - *A e C errate:* non è necessario salvare `R0, R1, R12` come callee-saved.
> - *D errata:* lo stacking hardware automatico avviene solo sulle **eccezioni/interrupt**, mai su `BL`.

---

### Domanda 15
In un firmware Cortex-M4, una variabile globale `volatile uint32_t pkt_count = 0;` viene incrementata nel `main()` con `pkt_count++;` e decrementata in una ISR UART con `pkt_count--;`. Quale affermazione è **CORRETTA**?

- **A)** Grazie a `volatile`, `pkt_count++` è atomico e thread-safe rispetto alla ISR.
- **B)** Esiste una **race condition**: `volatile` impedisce l'ottimizzazione del compilatore ma non rende atomica la sequenza `LDR`/`ADD`/`STR`; occorre usare `LDREX`/`STREX` o disabilitare brevemente l'IRQ.
- **C)** L'istruzione `ADD` su Arm modifica direttamente la memoria in un unico ciclo, quindi `volatile` è sufficiente.
- **D)** Rimuovere `volatile` risolve il problema perché il compilatore tiene `pkt_count` in un registro.

> **Risposta Corretta: B**
> **Spiegazione:** Arm è una architettura **Load/Store**: `pkt_count++` si traduce in `LDR -> ADD -> STR`. Se la ISR scatta tra `LDR` e `STR`, il decremento della ISR viene sovrascritto al ritorno nel `main()`. `volatile` garantisce solo visibilità al compilatore, **non** atomicità.
> - *A e C errate:* Arm non ha istruzioni memory-to-memory `INC [mem]`, e `volatile` non fornisce atomicità.
> - *D errata:* senza `volatile`, il `main()` potrebbe non vedere mai le modifiche fatte dalla ISR!

---

### Domanda 16
Un collega compila il modulo `main.c` con `-mcpu=cortex-m4 -mfpu=fpv4-sp-d16 -mfloat-abi=hard` e tenta di linkarlo con una libreria statica precompilata `libdsp.a` costruita con `-mfloat-abi=softfp`. Cosa accade al link time?

- **A)** Il link riesce senza errori e la FPU viene usata normalmente.
- **B)** Il linker fallisce con errore di incompatibilità ABI (`uses VFP register arguments, ... does not`).
- **C)** Il linker converte automaticamente i parametri tra `R0-R3` e `S0-S15`.
- **D)** Il link riesce, ma a runtime genera `UsageFault` (`NOCP`).

> **Risposta Corretta: B**
> **Spiegazione:** `-mfloat-abi=hard` passa i `float` nei registri FPU `S0-S15`, mentre `-mfloat-abi=softfp` usa comunque istruzioni FPU ma passa i `float` nei registri interi `R0-R3`. Le due convenzioni di chiamata sono **binariamente incompatibili** e il linker rifiuta di unirle (controllando gli attributi EABI `Tag_ABI_VFP_args`).
> - *A, C, D errate:* il linker blocca l'operazione a build time.

---

## Dominio 5 — Debug, Trace, Low-Power & Ottimizzazione (Domande 17–20)

### Domanda 17
Stai investigando un bug intermittente in produzione su Cortex-M4: una variabile globale `config_state` in SRAM viene occasionalmente sovrascritta da un puntatore impazzito. Non puoi fermare la CPU in polling manuale. Quale blocco hardware **CoreSight** devi configurare tramite debugger per bloccare l'esecuzione **esattamente** sull'istruzione che scrive a quell'indirizzo?

- **A)** `FPB` (Flash Patch and Breakpoint)
- **B)** `ITM` (Instrumentation Trace Macrocell)
- **C)** `DWT` (Data Watchpoint and Trace)
- **D)** `TPIU` (Trace Port Interface Unit)

> **Risposta Corretta: C**
> **Spiegazione:** Il blocco **DWT** fornisce comparatori hardware di **Data Watchpoint** su indirizzi SRAM/periferiche (in lettura, scrittura o entrambi) con zero overhead CPU, fermando il core esattamente quando l'indirizzo monitorato viene scritto.
> - *A errata:* `FPB` gestisce breakpoint sulle **istruzioni** (Fetch in Code space), non watchpoint sui dati.
> - *B errata:* `ITM` serve per il trace software (`printf` su SWO).
> - *D errata:* `TPIU` è solo l'interfaccia di uscita pin dei pacchetti trace.

---

### Domanda 18
Vuoi misurare il numero esatto di cicli di clock impiegati da una funzione crittografica su Cortex-M4 usando `DWT->CYCCNT`. Scrivi `DWT->CYCCNT = 0; DWT->CTRL |= 1;`, ma leggendo `DWT->CYCCNT` ottieni sempre `0`. Perché?

- **A)** `DWT->CYCCNT` funziona solo quando è collegata una sonda JTAG/SWD fisica.
- **B)** Non è stato abilitato il bit `TRCENA` (bit 24) in `CoreDebug->DEMCR`.
- **C)** Il contatore `DWT->CYCCNT` è un down-counter e va inizializzato a `0xFFFFFFFF`.
- **D)** Bisogna abilitare prima `SysTick` perché `DWT` condivide il suo prescaler.

> **Risposta Corretta: B**
> **Spiegazione:** Prima di accedere o avviare qualsiasi contatore del blocco `DWT` (o `ITM`), è **obbligatorio** abilitare il trace globale scrivendo `CoreDebug->DEMCR |= CoreDebug_DEMCR_TRCENA_Msk;` (bit 24). Senza `TRCENA = 1`, `DWT->CYCCNT` rimane fermo a `0`.
> - *A errata:* `DWT->CYCCNT` funziona anche in esecuzione stand-alone senza debugger collegato.
> - *C errata:* `CYCCNT` è un **up-counter** a 32-bit.
> - *D errata:* `DWT` è completamente indipendente da `SysTick`.

---

### Domanda 19
Un firmware IoT esegue la seguente sequenza per entrare in Sleep senza perdere interrupt arrivati durante il controllo di `flag_ready`:
```c
__disable_irq();        // PRIMASK = 1
if (!flag_ready) {
    __DSB();
    __WFI();
}
__enable_irq();         // PRIMASK = 0
```
Mentre la CPU è ferma su `__WFI()` (con `PRIMASK = 1`), arriva `RTC_Alarm_IRQ` (abilitato in `NVIC->ISER`). Cosa accade?

- **A)** Deadlock permanente: `PRIMASK = 1` impedisce a `WFI` di risvegliarsi.
- **B)** La CPU si risveglia immediatamente da `__WFI()`, esegue `__enable_irq()`, e **subito dopo** entra in `RTC_Alarm_IRQHandler`.
- **C)** La CPU entra subito in `RTC_Alarm_IRQHandler` anche con `PRIMASK = 1`, poi torna a `__enable_irq()`.
- **D)** `WFI` ignora l'interrupt perché manca `SCB->SCR.SEVONPEND = 1`.

> **Risposta Corretta: B**
> **Spiegazione:** Per specifica architetturale Arm, **`WFI` si risveglia su qualsiasi interrupt abilitato in NVIC anche se `PRIMASK = 1`**! Tuttavia, finché `PRIMASK = 1`, la ISR non viene eseguita; la CPU procede all'istruzione successiva (`__enable_irq()`), azzera `PRIMASK` e a quel punto prende immediatamente la ISR pending. Questo è il pattern ufficiale Arm per lo sleep atomico senza race condition.
> - *A errata:* è la trappola d'esame più famosa su `WFI`.
> - *C errata:* `PRIMASK = 1` impedisce l'ingresso nella ISR finché non viene rimosso.
> - *D errata:* `SEVONPEND` riguarda `WFE` e gli interrupt *disabilitati* in NVIC.

---

### Domanda 20
Un nodo sensore IoT a batteria funziona interamente a eventi: un timer a bassa potenza risveglia la MCU ogni 10 secondi, la ISR acquisisce il sensore I2C e invia un pacchetto BLE, mentre il `main()` non fa assolutamente nulla dopo l'inizializzazione. Quale bit di `SCB->SCR` dovresti impostare per massimizzare il risparmio energetico ed evitare l'overhead di ritorno a Thread Mode?

- **A)** `SCB->SCR.SEVONPEND = 1`
- **B)** `SCB->SCR.SLEEPONEXIT = 1` (insieme a `SLEEPDEEP = 1` se supportato dal power mode)
- **C)** `SCB->CCR.NONBASETHRDENA = 1`
- **D)** `SCB->CCR.STKALIGN = 0`

> **Risposta Corretta: B**
> **Spiegazione:** Impostando **`SLEEPONEXIT = 1`**, ogni volta che la CPU termina l'ultima ISR attiva e sta per tornare in Thread Mode, entra **automaticamente in Sleep/DeepSleep** senza eseguire l'unstacking dei registri di Thread Mode né alcun codice del `main()`. Al successivo interrupt, entra direttamente nella nuova ISR risparmiando cicli di clock ed energia.
> - *A errata:* `SEVONPEND` serve a svegliare `WFE` anche da IRQ disabilitati.
> - *C errata:* `NONBASETHRDENA` riguarda il rientro artificiale in Thread Mode da eccezioni annidate.
> - *D errata:* `STKALIGN` controlla l'allineamento a 8 byte dello stack su eccezione (su Armv7-M/v8-M è consigliato tenerlo a `1`).
