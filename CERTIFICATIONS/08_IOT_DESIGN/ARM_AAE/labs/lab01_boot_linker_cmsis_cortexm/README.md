# Lab 01 — Boot Sequence, Linker Script & AAPCS su Cortex-M4

## Obiettivo
Costruire da zero un firmware bare-metal minimale per **Arm Cortex-M4** (senza librerie vendor), scrivere il **Linker Script** (`.ld`) e lo **Startup Code** con Vector Table, relocazione `.data` e azzeramento `.bss`, compilare con `arm-none-eabi-gcc` e verificare tramite `readelf`, `objdump` e `size` il layout ELF, il Thumb bit (`[0] = 1`) e la calling convention **AAPCS**.

## Domini Coperti
- **Dominio 1:** Architettura Armv7E-M, istruzioni Thumb/Thumb-2, bit `[0]` del PC.
- **Dominio 4:** Boot sequence, Linker Script (LMA vs VMA), `.text`/`.data`/`.bss`, AAPCS (`R0-R3`, `R4-R11`, stack alignment).

## Prerequisiti
- Toolchain `arm-none-eabi-gcc` e `binutils` (`sudo apt install gcc-arm-none-eabi binutils-arm-none-eabi`).
- Ambiente Linux con accesso a `/tmp/`.

---

## Step 1 — Creazione Workspace e Linker Script (`linker.ld`)

```bash
mkdir -p /tmp/arm_aae_lab01 && cd /tmp/arm_aae_lab01

cat << 'EOF' > linker.ld
ENTRY(Reset_Handler)

MEMORY
{
  FLASH (rx)  : ORIGIN = 0x08000000, LENGTH = 256K
  SRAM  (rwx) : ORIGIN = 0x20000000, LENGTH = 64K
}

_estack = ORIGIN(SRAM) + LENGTH(SRAM);

SECTIONS
{
  .isr_vector :
  {
    . = ALIGN(4);
    KEEP(*(.isr_vector))
    . = ALIGN(4);
  } > FLASH

  .text :
  {
    . = ALIGN(4);
    *(.text*)
    *(.rodata*)
    . = ALIGN(4);
    _etext = .;
  } > FLASH

  _sidata = LOADADDR(.data);

  .data :
  {
    . = ALIGN(4);
    _sdata = .;
    *(.data*)
    . = ALIGN(4);
    _edata = .;
  } > SRAM AT > FLASH

  .bss (NOLOAD) :
  {
    . = ALIGN(4);
    _sbss = .;
    *(.bss*)
    *(COMMON)
    . = ALIGN(4);
    _ebss = .;
  } > SRAM
}
EOF
```

---

## Step 2 — Startup Code & Applicazione C (`startup_main.c`)

```bash
cat << 'EOF' > startup_main.c
#include <stdint.h>

extern uint32_t _estack, _sidata, _sdata, _edata, _sbss, _ebss;

void Reset_Handler(void);
void Default_Handler(void) { while (1) {} }
int  main(void);

/* Vector Table minimale (Initial MSP + Reset + NMI + HardFault) */
__attribute__((section(".isr_vector"), used))
const uint32_t vector_table[] = {
    (uint32_t)&_estack,
    (uint32_t)Reset_Handler,
    (uint32_t)Default_Handler, /* NMI */
    (uint32_t)Default_Handler  /* HardFault */
};

/* Variabili di test per verificare .rodata, .data e .bss */
const uint32_t fw_version = 0x00010203U;        /* .rodata (solo Flash) */
volatile uint32_t init_counter = 0xCAFEBABEU;   /* .data (LMA Flash -> VMA SRAM) */
volatile uint32_t zero_buffer[16];              /* .bss (solo SRAM, azzerato al boot) */

/* Funzione noinline per osservare AAPCS (R0-R3 + 5° argomento sullo stack!) */
__attribute__((noinline))
uint32_t aapcs_sum5(uint32_t a, uint32_t b, uint32_t c, uint32_t d, uint32_t e) {
    return a + b + c + d + e;
}

void Reset_Handler(void) {
    uint32_t *src = &_sidata;
    uint32_t *dst = &_sdata;
    while (dst < &_edata) { *dst++ = *src++; }

    dst = &_sbss;
    while (dst < &_ebss) { *dst++ = 0U; }

    (void)main();
    while (1) {}
}

int main(void) {
    zero_buffer[0] = aapcs_sum5(1, 2, 3, 4, init_counter);
    while (1) {
        __asm volatile ("nop");
    }
}
EOF
```

---

## Step 3 — Compilazione Bare-Metal e Ispezione Sezioni

```bash
arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -O2 -g \
  -ffreestanding -nostdlib -ffunction-sections -fdata-sections \
  -T linker.ld -Wl,--gc-sections -Wl,-Map=firmware.map \
  startup_main.c -o firmware.elf

arm-none-eabi-size firmware.elf
arm-none-eabi-readelf -S firmware.elf | grep -E "Name|isr_vector|text|data|bss"
```

### Output Atteso
```text
   text    data     bss     dec     hex filename
    144       4      64     212      d4 firmware.elf

  [Nr] Name              Type            Addr     Off    Size   ES Flg Lk Inf Al
  [ 1] .isr_vector       PROGBITS        08000000 010000 000010 00   A  0   0  4
  [ 2] .text             PROGBITS        08000010 010010 000080 00  AX  0   0  4
  [ 3] .data             PROGBITS        20000000 020000 000004 00  WA  0   0  4
  [ 4] .bss              NOBITS          20000004 020004 000040 00  WA  0   0  4
```
Osserva che `.bss` è marcata `NOBITS` (non occupa spazio nel binario Flash) e `.data` ha VMA `0x20000000` (SRAM).

---

## Step 4 — Verifica Vector Table (Thumb Bit) e AAPCS Disassembly

```bash
# Dump dei primi 16 byte della Vector Table in Flash
arm-none-eabi-objdump -s -j .isr_vector firmware.elf

# Disassembly di aapcs_sum5 per osservare il 5° argomento letto da [sp]
arm-none-eabi-objdump -d firmware.elf | grep -A 12 "<aapcs_sum5>:"
```

### Output Atteso
```text
Contents of section .isr_vector:
 08000000 00000120 11000008 49000008 49000008
          ^^^^^^^^ ^^^^^^^^
          MSP=0x20010000   Reset_Handler=0x08000011 (DISPARI -> Thumb bit=1!)

08000050 <aapcs_sum5>:
 8000050: 4408       add  r0, r1
 8000052: 4410       add  r0, r2
 8000054: 4418       add  r0, r3
 8000056: 9b00       ldr  r3, [sp, #0]   ; 5° argomento passato sullo stack (AAPCS)
 8000058: 4418       add  r0, r3
 800005a: 4770       bx   lr             ; Return in R0 (leaf function: nessun PUSH!)
```

---

## Verifica Finale
1. `arm-none-eabi-readelf -l firmware.elf` mostra che il segmento contenente `.data` ha `VirtAddr = 0x20000000` e `PhysAddr = 0x08000090` (LMA in Flash != VMA in SRAM).
2. Verifica cosa accade rimuovendo `KEEP(*(.isr_vector))` da `linker.ld` e ricompilando con `-Wl,--gc-sections`: la sezione `.isr_vector` scompare completamente!
3. Pulizia finale: `rm -rf /tmp/arm_aae_lab01`.
