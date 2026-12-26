# Lab 02 — NVIC Priority Grouping, Fault Analysis & MPU Protection

## Obiettivo
Simulare ed analizzare su **QEMU Cortex-M3 (`lm3s6965evb`)** la configurazione di `SCB->AIRCR.PRIGROUP`, l'abilitazione dei fault configurabili (`SHCSR`), la generazione controllata di un **UsageFault (`DIVBYZERO`)** e di una violazione **MPU (`MemManage`)**, ispezionando lo **stack frame hardware** (`R0-R3, R12, LR, PC, xPSR`), `EXC_RETURN` e `CFSR` tramite GDB.

## Domini Coperti
- **Dominio 2:** NVIC Priority Grouping, `EXC_RETURN`, Fault Handlers (`HardFault`, `UsageFault`, `MemManage`), `CFSR`/`HFSR`/`MMFAR`.
- **Dominio 3:** Configurazione MPU Armv7-M (`RNR`, `RBAR`, `RASR`), regioni XN e `PRIVDEFENA`, barriere `DSB`/`ISB`.

## Prerequisiti
- `arm-none-eabi-gcc`, `arm-none-eabi-gdb` (o `gdb-multiarch`), `qemu-system-arm`.

---

## Step 1 — Creazione Progetto di Diagnostica Fault & MPU

```bash
mkdir -p /tmp/arm_aae_lab02 && cd /tmp/arm_aae_lab02

cat << 'EOF' > fault_mpu.c
#include <stdint.h>

/* Registri SCB e MPU architetturali Cortex-M3/M4 (PPB 0xE000ED00) */
#define SCB_AIRCR  (*(volatile uint32_t *)0xE000ED0CU)
#define SCB_CCR    (*(volatile uint32_t *)0xE000ED14U)
#define SCB_SHCSR  (*(volatile uint32_t *)0xE000ED24U)
#define SCB_CFSR   (*(volatile uint32_t *)0xE000ED28U)
#define SCB_HFSR   (*(volatile uint32_t *)0xE000ED2CU)
#define SCB_MMFAR  (*(volatile uint32_t *)0xE000ED34U)

#define MPU_CTRL   (*(volatile uint32_t *)0xE000ED94U)
#define MPU_RNR    (*(volatile uint32_t *)0xE000ED98U)
#define MPU_RBAR   (*(volatile uint32_t *)0xE000ED9CU)
#define MPU_RASR   (*(volatile uint32_t *)0xE000EDA0U)

typedef struct {
    uint32_t r0, r1, r2, r3, r12, lr, pc, xpsr;
} exception_frame_t;

volatile uint32_t last_cfsr = 0;
volatile uint32_t last_pc   = 0;
volatile uint32_t last_mmfar = 0;

/* Buffer allineato a 256 byte per regione MPU Armv7-M (potenza di 2!) */
__attribute__((aligned(256))) volatile uint8_t protected_region[256];

void Fault_Dump_C(exception_frame_t *frame) {
    last_cfsr  = SCB_CFSR;
    last_pc    = frame->pc;
    last_mmfar = SCB_MMFAR;
    /* Breakpoint software per ispezione in GDB */
    __asm volatile ("bkpt #0");
    while (1) {}
}

__attribute__((naked)) void Fault_Trampoline(void) {
    __asm volatile (
        "tst lr, #4       \n"
        "ite eq           \n"
        "mrseq r0, msp    \n"
        "mrsne r0, psp    \n"
        "b Fault_Dump_C   \n"
    );
}

void Reset_Handler(void);
void Default_Handler(void) { while (1) {} }

__attribute__((section(".isr_vector"), used))
const uint32_t vectors[] = {
    0x20010000U,                  /* Initial MSP (64KB SRAM) */
    (uint32_t)Reset_Handler,
    (uint32_t)Default_Handler,    /* NMI */
    (uint32_t)Fault_Trampoline,   /* HardFault */
    (uint32_t)Fault_Trampoline,   /* MemManage */
    (uint32_t)Fault_Trampoline,   /* BusFault */
    (uint32_t)Fault_Trampoline    /* UsageFault */
};

static void mpu_protect_readonly(void *addr) {
    MPU_CTRL = 0; /* Disabilita MPU durante configurazione */
    MPU_RNR  = 0; /* Regione 0 */
    MPU_RBAR = (uint32_t)addr & ~0x1FU;
    /* SIZE=7 -> 2^(7+1)=256B, AP=0b110 (Read-Only Priv/Unpriv), XN=1, ENABLE=1 */
    MPU_RASR = (1U << 28) | (6U << 24) | (7U << 1) | 1U;
    /* ENABLE=1 | PRIVDEFENA=1 (mappa background per codice Privileged) */
    MPU_CTRL = (1U << 2) | 1U;
    __asm volatile ("dsb \n isb \n");
}

void Reset_Handler(void) {
    /* 1. Configura PRIGROUP = 4 (3 bit preemption, 5 bit sub) con VECTKEY 0x05FA */
    SCB_AIRCR = (0x05FAU << 16) | (4U << 8);

    /* 2. Abilita MemManage (bit 16), BusFault (17), UsageFault (18) e DIV_0_TRP (bit 4) */
    SCB_SHCSR |= (1U << 16) | (1U << 17) | (1U << 18);
    SCB_CCR   |= (1U << 4);

    /* 3. Configura regione MPU Read-Only + XN e tenta scrittura illegale */
    mpu_protect_readonly((void *)protected_region);
    protected_region[0] = 0xAAU; /* SCATENA MemManage (DACCVIOL + MMARVALID)! */

    while (1) {}
}
EOF
```

---

## Step 2 — Compilazione e Avvio su QEMU con Server GDB

```bash
cat << 'EOF' > qemu_lm3s.ld
ENTRY(Reset_Handler)
MEMORY {
  FLASH (rx)  : ORIGIN = 0x00000000, LENGTH = 256K
  SRAM  (rwx) : ORIGIN = 0x20000000, LENGTH = 64K
}
SECTIONS {
  .text : { KEEP(*(.isr_vector)) *(.text*) *(.rodata*) } > FLASH
  .bss  : { *(.bss*) *(COMMON) } > SRAM
}
EOF

arm-none-eabi-gcc -mcpu=cortex-m3 -mthumb -O0 -g -nostdlib \
  -T qemu_lm3s.ld fault_mpu.c -o fault_mpu.elf

# Avvia QEMU in background fermo al reset in attesa di GDB sulla porta 1234
qemu-system-arm -machine lm3s6965evb -nographic -kernel fault_mpu.elf -s -S &
QEMU_PID=$!
```

---

## Step 3 — Analisi Post-Mortem del Fault via GDB

```bash
gdb-multiarch -batch fault_mpu.elf \
  -ex "target remote :1234" \
  -ex "continue" \
  -ex "info registers lr ipsr" \
  -ex "printf \"CFSR=0x%08x  MMFAR=0x%08x  FaultPC=0x%08x\n\", last_cfsr, last_mmfar, last_pc" \
  -ex "x/i last_pc"

kill $QEMU_PID 2>/dev/null
```

### Output Atteso e Decodifica d'Esame
```text
Program received signal SIGTRAP, Trace/breakpoint trap.
Fault_Dump_C (frame=0x2000ffe0) at fault_mpu.c:30
lr             0xfffffff9   (EXC_RETURN: ritorno a Thread Mode usando MSP)
ipsr           0x4          (Exception #4 = MemManage Fault!)
CFSR=0x00000082  MMFAR=0x20000100  FaultPC=0x0000013c
=> 0x13c <Reset_Handler+92>: strb r3, [r2, #0]
```

Decodifica del valore **`CFSR = 0x00000082`** (byte basso `MMFSR = 0x82`):
- Bit 7 (`0x80`): **`MMARVALID = 1`** -> `SCB->MMFAR` (`0x20000100`) è valido e corrisponde esattamente a `&protected_region[0]`.
- Bit 1 (`0x02`): **`DACCVIOL = 1`** -> Data Access Violation (tentativo di scrittura `STRB` su regione MPU Read-Only).

---

## Verifica Finale
1. Modifica `fault_mpu.c` commentando `SCB_SHCSR |= ...` e riesegui: osserva che `ipsr` diventa `0x3` (**HardFault**) e `SCB->HFSR` ha il bit 30 **`FORCED = 1`** (escalation da `MemManage` disabilitato).
2. Sostituisci la scrittura MPU con una divisione per zero (`volatile int x = 10, y = 0; volatile int z = x / y;`) e verifica `CFSR = 0x02000000` (`UFSR.DIVBYZERO`, bit 25).
3. Pulizia finale: `rm -rf /tmp/arm_aae_lab02`.
