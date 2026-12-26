# 03 — Memoria, Cache, MPU & TrustZone-M

> **Peso d'esame:** 20% | **Target:** Cortex-M Memory Map, Endianness, Memory Ordering & Barriere (`DMB`/`DSB`/`ISB`), Cache Coherency, MPU (Armv7-M vs Armv8-M), Arm TrustZone-M (`SAU`/`IDAU`, `SG`, `BXNS`, `BLXNS`)

---

## 1. Cortex-M Fixed Memory Map (4 GB Address Space)

A differenza di Cortex-A, tutti i microcontrollori Cortex-M condividono una **mappa di memoria architetturale fissa a 32-bit (4 GB)**, progettata per ottimizzare gli attributi di default (cacheable, bufferable, Execute-Never) senza richiedere configurazione MPU al boot.

```text
0xFFFF_FFFF +-----------------------------------------------------+
            | Vendor-specific System / ROM Table                  |  XN, Device
0xE010_0000 +-----------------------------------------------------+
            | Private Peripheral Bus (PPB): NVIC, SCB, SysTick,   |  XN, Strongly-Ordered
            | MPU, SAU, DWT, ITM, FPU (0xE000_0000 - 0xE00F_FFFF) |  (solo Privileged!)
0xE000_0000 +-----------------------------------------------------+
            | External Device (1 GB: 0xA000_0000 - 0xDFFF_FFFF)   |  XN, Device
0xA000_0000 +-----------------------------------------------------+
            | External RAM    (1 GB: 0x6000_0000 - 0x9FFF_FFFF)   |  Normal, Exec OK
0x6000_0000 +-----------------------------------------------------+
            | Peripheral      (512 MB: 0x4000_0000 - 0x5FFF_FFFF) |  XN, Device
            | [Opz. Bit-Band Alias: 0x4200_0000 - 0x43FF_FFFF]    |
0x4000_0000 +-----------------------------------------------------+
            | SRAM            (512 MB: 0x2000_0000 - 0x3FFF_FFFF) |  Normal, Exec OK
            | [Opz. Bit-Band Alias: 0x2200_0000 - 0x23FF_FFFF]    |
0x2000_0000 +-----------------------------------------------------+
            | Code (Flash/ROM)(512 MB: 0x0000_0000 - 0x1FFF_FFFF) |  Normal, Exec OK
0x0000_0000 +-----------------------------------------------------+
```

- **XN (Execute Never):** tentare un instruction fetch da `Peripheral` (`0x4000_0000+`) o `PPB` (`0xE000_0000+`) genera immediatamente `MemManage` (`IACCVIOL`) anche con MPU disabilitata.
- **Bit-Banding (opzionale su Armv7-M, rimosso in Armv8-M):** mappa ogni singolo bit dei primi 1 MB di SRAM (`0x2000_0000`) o Peripheral (`0x4000_0000`) su una word a 32-bit nella regione Alias (`0x2200_0000` / `0x4200_0000`), garantendo operazioni RMW (Read-Modify-Write) **atomiche** a livello di bus senza disabilitare gli interrupt.

### Endianness: Little-Endian vs BE-8

- Il 99% dei SoC Cortex-M è **Little-Endian** (`SCB->AIRCR.ENDIANNESS = 0`): il byte meno significativo (LSB) risiede all'indirizzo più basso.
- In modalità Big-Endian su Armv7-M/v8-M, Arm utilizza **BE-8 (Byte-Invariant Big-Endian)**: gli **instruction fetch sono SEMPRE Little-Endian**, mentre solo gli accessi ai **dati** sono Big-Endian!
- Conversione veloce in software (es. header di rete TCP/IP in Big-Endian): istruzioni a singolo ciclo `REV` (inverti 4 byte in word 32-bit) e `REV16` (inverti ogni halfword 16-bit), esposte in CMSIS come `__REV()` e `__REV16()`.

---

## 2. Tipi di Memoria, Ordering e Barriere (`DMB`, `DSB`, `ISB`)

L'architettura Arm definisce tre tipi di memoria con regole di riordinamento diverse:

| Tipo Memoria | Riordinamento / Merging | Speculative Read | Uso Tipico |
| :--- | :---: | :---: | :--- |
| **Normal** | Sì (write combining, reordering, caching) | Sì | Flash, SRAM, SDRAM |
| **Device** | No riordinamento tra accessi Device (stesso block); write buffering possibile (`nGnRE`/`nGnRnE`) | No | Registri periferiche (UART, SPI, GPIO) |
| **Strongly-Ordered** *(Armv8-M: Device-nGnRnE)* | No riordinamento, no buffering, completamento sincrono | No | PPB (`NVIC`, `SCB`), mailbox critiche |

### Le Tre Barriere Architetturali Arm

```text
+-----+-------------------------------------------------------------------+
| DMB | Data Memory Barrier: garantisce che tutti gli accessi in memoria  |
|     | precedenti siano VISIBILI prima di qualsiasi accesso successivo.  |
|     | NON blocca l'esecuzione di istruzioni non-memoria successive.     |
+-----+-------------------------------------------------------------------+
| DSB | Data Synchronization Barrier: più forte di DMB. Blocca l'intera   |
|     | CPU finché TUTTI gli accessi in memoria e le operazioni di cache/ |
|     | TLB/write-buffer precedenti non sono COMPLETATI.                  |
+-----+-------------------------------------------------------------------+
| ISB | Instruction Synchronization Barrier: svuota la pipeline del core  |
|     | e ricarica le istruzioni successive dalla cache/memoria.          |
+-----+-------------------------------------------------------------------+
```

### Quando Usare Quale Barriera? (Scenari Reali d'Esame)

| Scenario | Sequenza Obbligatoria | Motivazione |
| :--- | :--- | :--- |
| Scrittura buffer DMA in SRAM, poi scrittura registro `DMA_START` | `__DMB();` tra buffer e trigger | Impedisce al bus/CPU di avviare il DMA prima che i dati siano visibili in SRAM. |
| Disabilitare un IRQ in `NVIC->ICER` e poi entrare in `WFI` o cambiare stato | `__DSB(); __ISB();` | Assicura che la scrittura in NVIC sia completata e nessuna ISR residua entri nella pipeline. |
| Modifica di `SCB->VTOR`, `MPU->CTRL`, `CONTROL` (es. switch `MSP`->`PSP`) | `__DSB(); __ISB();` | Le istruzioni già in fetch/decode devono essere scartate e rilette con il nuovo contesto. |
| Self-modifying code o scrittura in Flash + invalidazione I-Cache | `SCB_CleanDCache(); SCB_InvalidateICache(); __DSB(); __ISB();` | Coerenza tra D-Cache, memoria e pipeline istruzioni. |

---

## 3. Cache & Coerenza (Cortex-M7 / Cortex-A)

Su core con **D-Cache** (es. Cortex-M7 con 4-64 KB I/D-Cache Write-Back / Write-Through):
- **Problema DMA:** il DMA accede direttamente alla SRAM fisica **bypassando la D-Cache** della CPU!
  - **TX (CPU -> Periferica via DMA):** la CPU scrive nel buffer in D-Cache (dirty lines). Prima di avviare il DMA bisogna chiamare **`SCB_CleanDCache_by_Addr(buf, len)`** (svuota le linee dirty in SRAM).
  - **RX (Periferica -> CPU via DMA):** il DMA scrive nuovi dati in SRAM mentre la CPU ha vecchi dati cached. Prima di leggere il buffer dalla CPU bisogna chiamare **`SCB_InvalidateDCache_by_Addr(buf, len)`** (scarta le linee in cache forzando il reload dalla SRAM).
  - **Alternativa Zero-Overhead:** configurare il buffer DMA in una regione **MPU Non-Cacheable** (o in **DTCM** su Cortex-M7, sempre non-cached e deterministica).

> **Trappola d'esame**: Su Cortex-M7 una linea di cache è lunga **32 byte**. Se si chiama `SCB_InvalidateDCache_by_Addr()` su un buffer **non allineato a 32 byte**, l'invalidazione distrugge anche le variabili adiacenti che condividono la stessa cache line (perdita silenziosa di dati dirty!). I buffer DMA vanno sempre allineati con `__attribute__((aligned(32)))` e dimensionati a multipli di 32 byte.

---

## 4. MPU (Memory Protection Unit): Armv7-M vs Armv8-M

L'MPU consente a un RTOS o firmware safety-critical di isolare i task (es. stack overflow guard, protezione periferiche da Thread Unprivileged, regioni XN anti-code-injection).

| Caratteristica | Armv7-M (Cortex-M3/M4/M7) | Armv8-M (Cortex-M23/M33/M55) |
| :--- | :--- | :--- |
| **Definizione Regione** | Base Address (`MPU_RBAR`) + Size (`2^(N+1)`) + Attributi (`MPU_RASR`) | Base Address (`MPU_RBAR`, allineato a 32B) + Limit Address (`MPU_RLAR`, allineato a 32B) |
| **Vincolo Dimensione** | **Potenza di 2** (32 B .. 4 GB) e **allineata alla propria dimensione**! | Qualsiasi multiplo di **32 byte** (nessun vincolo potenza di 2!) |
| **Sub-regions** | 8 sub-regioni disabilitabili (`SRD` bitmask) per regioni >= 256 B | Rimosse (non più necessarie grazie a `RLAR`) |
| **Regioni Sovrapposte** | **Permesse**: vince la regione con numero di indice più alto | **VIETATE**: un accesso che colpisce 2 regioni genera `MemManage`! |
| **Attributi Memoria** | Codificati in `TEX`, `C`, `B`, `S` dentro `MPU_RASR` | Tabella indiretta `MPU_MAIR0`/`MAIR1` (8 slot `AttrIndx[2:0]` in `RLAR`) |
| **Background Region** | `MPU_CTRL.PRIVDEFENA = 1`: consente mappa default al codice Privileged | Identico (`PRIVDEFENA = 1`), ma separato tra Secure (`MPU_S`) e Non-Secure (`MPU_NS`) |

---

## 5. Arm TrustZone-M (Armv8-M Security Extension — Cortex-M33)

TrustZone-M fornisce **isolamento hardware** a bassissima latenza (senza hypervisor/monitor software) tra due mondi:
- **Secure State (S):** Root-of-Trust, chiavi crittografiche, secure boot, TLS stack, periferiche sensibili.
- **Non-Secure State (NS):** Applicazione IoT, RTOS, stack di rete, codice di terze parti.

```text
+----------------------------------+     +----------------------------------+
|        SECURE STATE (S)          |     |       NON-SECURE STATE (NS)      |
|  Registri bancati: MSP_S, PSP_S  |     |  Registri bancati: MSP_NS,PSP_NS |
|  VTOR_S, MPU_S, SCB_S, SysTick_S |     |  VTOR_NS, MPU_NS, SCB_NS         |
|                                  |     |                                  |
|  [Funzione Secure]               |     |  [Applicazione NS]               |
|         ^                        |     |         |                        |
|         |                        |     |         | BL (chiamata veneer)   |
|  +------+---------------------+  |     |         v                        |
|  | Regione NSC (Non-Secure    |<-+-----+---------+                        |
|  | Callable): istruzione `SG` |  |                                        |
|  +----------------------------+  |     Ritorno sicuro: `BXNS LR`          |
+----------------------------------+     (pulisce registri & bit[0] LR = 0)
```

### SAU vs IDAU e Classificazione della Memoria

L'intero spazio di indirizzamento 4 GB è partizionato in 3 tipi di regioni:
1. **Secure (S):** accessibile solo da CPU in stato Secure (accesso da NS genera `SecureFault`).
2. **Non-Secure Callable (NSC):** speciale regione Secure che può contenere l'istruzione **`SG` (Secure Gateway)** come unico punto di ingresso legale dallo stato NS allo stato S.
3. **Non-Secure (NS):** accessibile sia da NS che da S (ma la CPU Secure NON può eseguire codice in NS direttamente — genera `SecureFault` — deve usare `BLXNS`/`BXNS`).

- **IDAU (Implementation Defined Attribution Unit):** logica fissa esterna al core definita dal produttore del SoC.
- **SAU (Security Attribution Unit):** programmabile dal software Secure al boot (`SAU->RNR`, `SAU->RBAR`, `SAU->RLAR`).
- **Regola di combinazione IDAU + SAU:** vince sempre l'attributo **più restrittivo** (`Secure > NSC > Non-Secure`).

### Istruzioni Chiave TrustZone-M (CMSE — Cortex-M Security Extensions)

- **`SG` (Secure Gateway):** prima istruzione obbligatoria in una regione NSC per transire da NS -> S. Se un codice NS salta a un indirizzo Secure che non è in NSC o non inizia con `SG`, l'hardware genera `SecureFault` (`INVEP`).
- **`BXNS` / `BLXNS`:** usate dal codice Secure per chiamare una callback NS o ritornare allo stato NS (bit `[0]` del registro target = `0` indica transizione a NS; `BLXNS` spinge sullo stack Secure un `FNC_RETURN = 0xFEFF_FFFF` e azzera i registri per evitare data leakage).
- **`TT` / `TTT` / `TTA` (Test Target):** interrogano SAU/IDAU/MPU per verificare in 1 ciclo che un puntatore passato dal mondo NS punti davvero a memoria NS (previene l'attacco *Confused Deputy*, esposto da CMSIS come `cmse_check_address_range()`).

> **Trappola d'esame**: Un codice Secure che accetta un puntatore `uint8_t *buf` da una chiamata Non-Secure (via `__attribute__((cmse_nonsecure_entry))`) **DEVE** sempre validare il puntatore con `cmse_check_address_range(..., CMSE_NONSECURE)` (che usa l'istruzione `TT`). Senza questo controllo, il codice NS potrebbe passare l'indirizzo di una chiave segreta in SRAM Secure e farla sovrascrivere o leggere dal codice Secure stesso!
