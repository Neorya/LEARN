# 01 — Architettura Arm & Famiglie Cortex

> **Peso d'esame:** 20% | **Target:** Armv6-M, Armv7-M, Armv8-M (Cortex-M0+/M4/M33) vs Armv8-A (Cortex-A53/A55/A76)

---

## 1. Profili Architetturali Arm: A, R, M

Arm definisce l'architettura tramite **ISA (Instruction Set Architecture)** raggruppata in tre profili applicativi distinti:

| Caratteristica | Profilo **A** (Application) | Profilo **R** (Real-Time) | Profilo **M** (Microcontroller) |
| :--- | :--- | :--- | :--- |
| **Esempi Core** | Cortex-A53, A55, A72, A78 | Cortex-R5, R52, R82 | Cortex-M0+, M3, M4, M7, M33, M55 |
| **Architettura** | Armv8-A / Armv9-A (AArch64 + AArch32) | Armv7-R / Armv8-R | Armv6-M / Armv7-M / Armv8-M / Armv8.1-M |
| **Gestione Memoria** | **MMU** completa (Virtual Memory, Page Tables) | **MPU** (PMSA, deterministica) | **MPU** opzionale (PMSA, 8/16 regioni) |
| **OS Tipico** | Linux, Android, QNX, Hypervisor | RTOS safety-critical (AUTOSAR, VxWorks) | Bare-metal, FreeRTOS, Zephyr, RTX5 |
| **Interrupt Controller** | Esterno (**GICv2/v3/v4**) | Esterno (GIC / VIC) | Integrato (**NVIC** a bassissima latenza) |
| **Instruction Set** | A64 (32-bit fixed), A32, T32 | A32, T32 | Solo **Thumb / Thumb-2** (T32) |
| **Determinismo** | Basso (cache, branch predictor, OoO) | Altissimo (TCM, lockstep dual-core) | Altissimo (12-15 cicli latenza interrupt) |

### Confronto Famiglie Cortex-M Chiave per l'Esame

| Feature | Cortex-M0+ | Cortex-M4 | Cortex-M7 | Cortex-M33 |
| :--- | :--- | :--- | :--- | :--- |
| **Architettura** | Armv6-M | Armv7E-M | Armv7E-M | Armv8-M Mainline |
| **Pipeline** | 2 stadi | 3 stadi | 6 stadi (superscalare dual-issue) | 3 stadi |
| **ISA** | Subset Thumb (56 istruzioni) | Thumb + Thumb-2 + DSP | Thumb + Thumb-2 + DSP | Thumb + Thumb-2 + DSP + CMSE |
| **FPU** | No | Opzionale (FPv4-SP, single) | Opzionale (FPv5-SP/DP, double) | Opzionale (FPv5-SP) |
| **Cache / TCM** | No | No (di serie) | I-Cache/D-Cache + ITCM/DTCM | Dipende dal SoC (sistema esterno) |
| **MPU** | Opzionale (8 regioni) | Opzionale (8 regioni) | Opzionale (8 o 16 regioni) | Opzionale (fino a 16, Armv8-M) |
| **TrustZone-M** | No | No | No | **Sì** (opzionale, Security Ext.) |
| **Stack Limit Reg.** | No | No | No | **Sì** (`MSPLIM`, `PSPLIM`) |
| **Bus Interface** | AHB-Lite + Single-cycle I/O | 3× AHB-Lite (I-Code, D-Code, Sys) | AXI4 (64-bit) + AHBP + AHBS | AHB5 (con TrustZone attributes) |

---

## 2. Modello dei Registri Cortex-M (Armv7-M / Armv8-M)

Cortex-M è una architettura **Load/Store RISC a 32-bit** con 16 registri core (`R0-R15`) e registri speciali di controllo/stato.

```text
+-------------------------------------------------------------------+
|                     REGISTRI CORE CORTEX-M                        |
+-------------------+-----------------------------------------------+
| R0 - R3           | Low registers (argomenti, return, scratch)    |
| R4 - R7           | Low registers (callee-saved, Thumb 16-bit OK) |
+-------------------+-----------------------------------------------+
| R8 - R11          | High registers (callee-saved, Thumb-2 32-bit) |
| R12 (IP)          | Intra-Procedure-call scratch register         |
+-------------------+-----------------------------------------------+
| R13 (SP)          | Banked Stack Pointer:                         |
|                   |   - MSP (Main Stack Pointer)   [Handler/Reset]|
|                   |   - PSP (Process Stack Pointer)[Thread/RTOS]  |
+-------------------+-----------------------------------------------+
| R14 (LR)          | Link Register (return address / EXC_RETURN)   |
| R15 (PC)          | Program Counter (bit[0] letto 0, Thumb state) |
+-------------------+-----------------------------------------------+
|                    REGISTRI SPECIALI (MRS/MSR)                    |
+-------------------+-----------------------------------------------+
| xPSR              | Composite: APSR | IPSR | EPSR                 |
| PRIMASK (1-bit)   | Maschera tutte le eccezioni configurabili     |
| FAULTMASK (1-bit) | Maschera anche HardFault (auto-clear on exit) |
| BASEPRI (8-bit)   | Maschera eccezioni con priorità >= BASEPRI    |
| CONTROL (2/3-bit) | nPRIV (bit 0), SPSEL (bit 1), FPCA (bit 2)    |
| MSPLIM / PSPLIM   | (Solo Armv8-M) Limite inferiore stack         |
+-------------------+-----------------------------------------------+
```

### Dettaglio di `xPSR` (Program Status Register)

```text
31 30 29 28 27 26 25 24 | 23..20 | 19..16 | 15..10 | 9 | 8..0
 N  Z  C  V  Q  ICI/IT T|  Res   | GE[3:0]| ICI/IT |Res| Exception Number
<------- APSR --------->           <-DSP->              <---- IPSR ---->
                  <EPSR>                    <EPSR>
```

- **APSR (Application PSR):**
  - `N` (Negative), `Z` (Zero), `C` (Carry), `V` (Overflow): flag ALU aggiornati dalle istruzioni con suffisso `S` (es. `ADDS`, `SUBS`, `CMP`).
  - `Q` (Saturation): sticky flag impostato da istruzioni DSP saturanti (`SSAT`, `QADD`); si resetta solo via software (`MSR`).
  - `GE[3:0]` (Greater than or Equal): usato da istruzioni SIMD (`SEL`, `SADD8`).
- **IPSR (Interrupt PSR):** contiene l'Exception Number corrente (`0` = Thread Mode, `2` = NMI, `3` = HardFault, `15` = SysTick, `>=16` = IRQ esterni `IRQ0..IRQn`). È **read-only**.
- **EPSR (Execution PSR):**
  - Bit 24 `T` (Thumb bit): deve essere sempre `1` su Cortex-M. Tentare di azzerarlo (es. `BX` a un indirizzo pari) causa immediatamente un `UsageFault` (`INVSTATE`).
  - `ICI/IT`: stato di esecuzione per istruzioni interrompibili (`LDM`/`STM`) e blocchi condizionali `IT` (If-Then). Non è leggibile direttamente con `MRS` (ritorna `0`), ma viene salvato sullo stack durante le eccezioni.

### Modalità Operative e Livelli di Privilegio (Cortex-M)

| Modalità | Privilegio | Stack Pointer Utilizzabile | Tipico Utilizzo |
| :--- | :--- | :--- | :--- |
| **Thread Mode** (Reset) | **Privileged** (`CONTROL.nPRIV = 0`) | `MSP` (`SPSEL=0`) o `PSP` (`SPSEL=1`) | Codice bare-metal, kernel RTOS |
| **Thread Mode** (User) | **Unprivileged** (`CONTROL.nPRIV = 1`) | `MSP` o `PSP` (tipicamente `PSP`) | Task applicativi isolati via MPU |
| **Handler Mode** | Sempre **Privileged** | Sempre **`MSP`** | Tutte le ISR ed Exception Handlers |

> **Trappola d'esame**: Un codice in **Thread Mode Unprivileged** (`CONTROL.nPRIV = 1`) **NON** può tornare in modalità Privileged scrivendo `CONTROL.nPRIV = 0` tramite `MSR`. La scrittura viene silenziosamente ignorata! L'unico modo per passare da Unprivileged a Privileged è generare un'eccezione (tipicamente l'istruzione `SVC #imm`), entrare in Handler Mode (che è sempre Privileged), e lì modificare `CONTROL.nPRIV = 0` prima del ritorno.

---

## 3. Confronto Architetturale: Armv8-A (Cortex-A) vs Cortex-M

L'esame AAE verifica la capacità di distinguere il modello Cortex-M dal modello Armv8-A (AArch64):

- **Registri AArch64:** 31 registri general-purpose a 64-bit (`X0-X30`, con viste a 32-bit `W0-W30`), registro zero dedicato (`XZR`/`WZR`), Stack Pointer per livello (`SP_EL0..SP_EL3`), `PC` **non** è un registro general-purpose direttamente scrivibile.
- **Exception Levels (EL0 – EL3):**
  - `EL0`: Applicazioni utente (Unprivileged).
  - `EL1`: Kernel OS (Linux, RTOS).
  - `EL2`: Hypervisor (KVM, Xen, virtualization).
  - `EL3`: Secure Monitor (Arm Trusted Firmware / TF-A, gestisce il passaggio Secure/Non-Secure World tramite `SMC`).
- **Interrupt Controller:** Cortex-A usa il **GIC (Generic Interrupt Controller)** e distingue `IRQ` (normale) da `FIQ` (Fast Interrupt, tipicamente instradato al Secure World o EL3), senza stacking automatico hardware dei registri `X0-X30` (a differenza di Cortex-M).

---

## 4. Pipeline e Instruction Set Thumb / Thumb-2

### Pipeline Cortex-M (3 stadi: Fetch - Decode - Execute)

```text
Ciclo 1: [Fetch I1]
Ciclo 2: [Decode I1] [Fetch I2]
Ciclo 3: [Exec  I1]  [Decode I2] [Fetch I3]  <-- PC durante Exec I1 = addr(I1) + 4
```

- A causa della pipeline storica Arm, quando un'istruzione legge `PC` (es. `LDR R0, [PC, #offset]` per literal pool), il valore letto è `indirizzo_istruzione_corrente + 4` (allineato a 4 byte).
- Un **branch** (`B`, `BL`, `BX`, `CBZ`) svuota la pipeline introducendo una penalità di 1-3 cicli (mitigata su Cortex-M4/M7 dal prefetch buffer e branch target cache).

### Thumb (16-bit) vs Thumb-2 (misto 16/32-bit)

- **Thumb 16-bit:** elevatissima densità di codice (fondamentale per Flash piccole su MCU), accesso prevalente ai registri `R0-R7`, immediati limitati.
- **Thumb-2 (Armv7-M / Armv8-M):** mescola liberamente istruzioni a **16-bit** e **32-bit** senza cambio di stato (`BX`), offrendo prestazioni quasi equivalenti ad ARM 32-bit con il ~30% in meno di occupazione Flash.
- **Istruzione `IT` (If-Then):** permette l'esecuzione condizionale fino a 4 istruzioni successive senza branch (evitando pipeline flush):
  ```armasm
  CMP   R0, R1        ; Imposta flag N, Z, C, V
  ITTE  GT            ; If-Then-Then-Else su Greater Than
  SUBGT R0, R0, R1    ; Eseguita se R0 > R1
  ADDGT R2, R2, #1    ; Eseguita se R0 > R1
  SUBLE R1, R1, R0    ; Eseguita se R0 <= R1 (condizione inversa)
  ```
- **Bit-field & DSP (Armv7E-M / Armv8-M):** `UBFX`/`SBFX` (extract bitfield), `BFI` (insert), `RBIT` (reverse bits), `CLZ` (count leading zeros), `REV`/`REV16` (endian swap), `MLA`/`SMLAD` (Multiply-Accumulate a singolo ciclo).

### Verifica ISA e Disassembly con GCC Toolchain

```bash
# Compilazione mirata per Cortex-M4 con FPU hardware (ABI hard)
arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -mfpu=fpv4-sp-d16 -mfloat-abi=hard \
  -O2 -c signal_dsp.c -o signal_dsp.o

# Ispezione istruzioni 16-bit vs 32-bit Thumb-2
arm-none-eabi-objdump -d -S signal_dsp.o
```

Nell'output di `objdump`, le istruzioni Thumb 16-bit mostrano 4 cifre hex (es. `4408   add r0, r1`), mentre le istruzioni Thumb-2 32-bit mostrano due halfword (es. `eb01 0002   add.w r0, r1, r2`). Il suffisso `.n` forza 16-bit (narrow), `.w` forza 32-bit (wide).

---

## 5. Quando Usare Quale Core Cortex?

| Scenario Applicativo | Core Consigliato | Motivazione Tecnica |
| :--- | :--- | :--- |
| Sensore BLE ultra-low-power, costo < \$0.50 | **Cortex-M0+** | Pipeline 2 stadi, bassissima area silicio, Single-cycle I/O port, consumo minimo. |
| Controllo motore FOC, audio DSP, filtri FIR/IIR | **Cortex-M4** (con FPU) | Istruzioni SIMD/MAC a 1 ciclo (`SMLAD`, `SSAT`) + FPU single-precision. |
| Gateway IoT connesso con root-of-trust hardware | **Cortex-M33** | TrustZone-M integrato, `MSPLIM`/`PSPLIM` anti-stack overflow, DSP + FPU. |
| Elaborazione video, UI complessa, Linux embedded | **Cortex-A53 / A55** | MMU completa, AArch64, NEON SIMD 128-bit, supporto multi-core SMP. |

> **Trappola d'esame**: Su Cortex-M0+ (Armv6-M) **NON** esistono i registri `BASEPRI` e `FAULTMASK`, né i fault handler separati (`MemManage`, `BusFault`, `UsageFault`): tutte le condizioni di errore confluiscono direttamente in `HardFault`. Inoltre Cortex-M0+ non supporta accessi unaligned (un `LDR` a indirizzo non multiplo di 4 genera sempre `HardFault`).
