# Lab 03 — TrustZone-M (CMSE), Profiling DWT & Low-Power WFI/WFE

## Obiettivo
Compilare codice **Armv8-M Cortex-M33 con TrustZone-M (`-mcmse`)** generando la tabella veneer `.gnu.sgstubs` con istruzioni **`SG` (Secure Gateway)** e ritorno sicuro **`BXNS`**, validare puntatori Non-Secure tramite `cmse_check_address_range` (istruzione `TT`), e implementare un micro-benchmark con **`DWT->CYCCNT`** e sequenza atomica **Low-Power (`SCR.SLEEPDEEP` + `WFI`)**.

## Domini Coperti
- **Dominio 3:** Arm TrustZone-M (Secure vs Non-Secure, NSC, `SG`, `BXNS`, `TT` / CMSE).
- **Dominio 5:** CoreSight `DWT->CYCCNT`, `CoreDebug->DEMCR`, Low-Power `WFI`/`WFE`, `SCB->SCR` (`SLEEPDEEP`, `SLEEPONEXIT`), ottimizzazione `-Os` vs `-O3`.

## Prerequisiti
- `arm-none-eabi-gcc` (>= versione 9, con supporto `cortex-m33` e `-mcmse`) e `arm-none-eabi-objdump`.

---

## Step 1 — Scrittura Modulo Secure TrustZone-M (`secure_api.c`)

```bash
mkdir -p /tmp/arm_aae_lab03 && cd /tmp/arm_aae_lab03

cat << 'EOF' > secure_api.c
#include <stdint.h>
#include <arm_cmse.h>

/* Registri CoreSight DWT & SCB Low-Power */
#define DEMCR       (*(volatile uint32_t *)0xE000EDFCU)
#define DWT_CTRL    (*(volatile uint32_t *)0xE0001000U)
#define DWT_CYCCNT  (*(volatile uint32_t *)0xE0001004U)
#define SCB_SCR     (*(volatile uint32_t *)0xE000ED10U)

static const uint32_t secret_key[4] = {0x11223344U, 0x55667788U, 0x99AABBCCU, 0xDDEEFF00U};

/* Entry point esposto al mondo Non-Secure (genera veneer SG in .gnu.sgstubs!) */
__attribute__((cmse_nonsecure_entry))
int32_t secure_sign_buffer(uint8_t *ns_buf, uint32_t len) {
    /* Difesa Confused Deputy: verifica via istruzione TT che ns_buf sia in SRAM NS */
    if (cmse_check_address_range(ns_buf, len, CMSE_NONSECURE | CMSE_MPU_READWRITE) == NULL) {
        return -1; /* Rifiuta puntatore Secure o non valido! */
    }
    uint32_t acc = secret_key[0];
    for (uint32_t i = 0; i < len; i++) {
        acc ^= ns_buf[i];
    }
    return (int32_t)acc;
}

/* Profiling esatto in cicli CPU via DWT->CYCCNT */
uint32_t profile_compute(uint32_t n) {
    DEMCR |= (1U << 24);      /* TRCENA = 1 */
    DWT_CYCCNT = 0U;
    DWT_CTRL |= 1U;           /* CYCCNTENA = 1 */

    uint32_t start = DWT_CYCCNT;
    volatile uint32_t sum = 0;
    for (uint32_t i = 0; i < n; i++) {
        sum += (i * 3U) ^ 0x5AU;
    }
    return DWT_CYCCNT - start;
}

/* Ingresso atomico in DeepSleep senza race condition con WFI */
void enter_deepsleep_atomic(volatile uint32_t *wakeup_flag) {
    SCB_SCR |= (1U << 2);              /* SLEEPDEEP = 1 */
    __asm volatile ("cpsid i" ::: "memory");
    if (*wakeup_flag == 0U) {
        __asm volatile ("dsb \n wfi \n");
    }
    __asm volatile ("cpsie i" ::: "memory");
}
EOF
```

---

## Step 2 — Compilazione CMSE (`-mcmse`) e Link con Import Library (`--cmse-implib`)

```bash
cat << 'EOF' > secure.ld
MEMORY {
  FLASH_S   (rx)  : ORIGIN = 0x10000000, LENGTH = 240K
  FLASH_NSC (rx)  : ORIGIN = 0x1003C000, LENGTH = 16K
  SRAM_S    (rwx) : ORIGIN = 0x30000000, LENGTH = 64K
}
SECTIONS {
  .text : { *(.text*) *(.rodata*) } > FLASH_S
  .gnu.sgstubs : ALIGN(32) {
    *(.gnu.sgstubs*)
  } > FLASH_NSC
  .bss : { *(.bss*) *(COMMON) } > SRAM_S
}
EOF

arm-none-eabi-gcc -mcpu=cortex-m33 -mthumb -mcmse -O2 -ffreestanding -nostdlib \
  -T secure.ld \
  -Wl,--cmse-implib -Wl,--out-implib=secure_gateway_lib.o \
  secure_api.c -o secure_fw.elf
```

---

## Step 3 — Verifica Disassembly: `SG`, `TT`, `BXNS` e Clearing dei Registri

```bash
# 1. Ispezione della regione NSC (.gnu.sgstubs): presenza di SG!
arm-none-eabi-objdump -d -j .gnu.sgstubs secure_fw.elf

# 2. Ispezione di secure_sign_buffer: presenza di TT e BXNS!
arm-none-eabi-objdump -d secure_fw.elf | grep -A 28 "<__acle_se_secure_sign_buffer>:"
```

### Output Atteso
```text
Disassembly of section .gnu.sgstubs:
1003c000 <secure_sign_buffer>:
1003c000: e97f e97f   sg                     ; <--- Secure Gateway in regione NSC!
1003c004: f7c4 b800   b.w  10000008 <__acle_se_secure_sign_buffer>

Disassembly of <__acle_se_secure_sign_buffer>:
...
  tt   r3, r0                                ; <--- Test Target su indirizzo inizio!
  tt   r2, r1                                ; <--- Test Target su indirizzo fine!
...
  mov  r1, r0                                ; Pulizia registri scratch anti-leakage!
  mov  r2, r0
  mov  r3, r0
  msr  APSR_nzcvq, r0                        ; Pulizia flag APSR!
  bxns lr                                    ; <--- Ritorno sicuro allo stato Non-Secure!
```

---

## Step 4 — Confronto Ottimizzazione `-Os` vs `-O3` su `profile_compute`

```bash
arm-none-eabi-gcc -mcpu=cortex-m33 -mthumb -Os -c secure_api.c -o opt_os.o
arm-none-eabi-gcc -mcpu=cortex-m33 -mthumb -O3 -c secure_api.c -o opt_o3.o
arm-none-eabi-size opt_os.o opt_o3.o
```

Osserva come `-Os` riduce la dimensione `.text` (meno fetch dalla Flash, minor consumo dinamico su loop non critici), mentre `-O3` applica loop unrolling aumentando il footprint Flash ma riducendo i cicli totali (ideale per Race-to-Sleep su algoritmi DSP).

---

## Verifica Finale
1. Verifica con `arm-none-eabi-nm secure_gateway_lib.o` che l'import library esporti **solo** il simbolo `secure_sign_buffer` all'indirizzo `0x1003c001` (nella regione NSC con Thumb bit=1), e **non** esponga `secret_key` né `profile_compute`.
2. Controlla nel disassembly di `enter_deepsleep_atomic` la sequenza esatta `cpsid i` -> `dsb` -> `wfi` -> `cpsie i`.
3. Pulizia finale: `rm -rf /tmp/arm_aae_lab03`.
