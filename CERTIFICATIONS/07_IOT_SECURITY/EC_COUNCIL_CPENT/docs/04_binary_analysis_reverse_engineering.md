# 04 — Binary Analysis, Fuzzing & Reverse Engineering

## 1. Obiettivi del Dominio CPENT

Il quarto dominio CPENT valuta la comprensione dell'architettura della memoria dei processi, delle tecniche di analisi statica e dinamica dei binari (ELF/PE), del fuzzing per la scoperta di difetti di robustezza e dei moderni meccanismi di protezione del compilatore e del sistema operativo.

---

## 2. Layout della Memoria di un Processo (Linux ELF)

Comprendere come un eseguibile ELF viene mappato nello spazio di indirizzamento virtuale è essenziale per analizzare bug di gestione della memoria e verificare le mitigazioni attive.

```text
Indirizzi Alti
+-----------------------------------+
| Stack (cresce verso il basso)     |  Variabili locali, frame di chiamata,
|  [saved RBP | return address]     |  indirizzi di ritorno, canary
+-----------------------------------+
|                v                  |
|   Librerie Condivise (libc, etc.) |  Mappate via mmap() (randomizzate da ASLR)
|                ^                  |
+-----------------------------------+
| Heap (cresce verso l'alto)        |  Allocazioni dinamiche (malloc/free)
+-----------------------------------+
| .bss  (variabili non iniz.)       |
| .data (variabili globali iniz.)   |
| .rodata (costanti/stringhe)       |
| .text (codice eseguibile)         |  Sezione in sola lettura + esecuzione
+-----------------------------------+
Indirizzi Bassi
```

---

## 3. Protezioni di Compilazione e Sistema Operativo

I moderni compilatori (GCC/Clang) e kernel integrano molteplici difese per impedire la corruzione del flusso di controllo (Control Flow Integrity):

| Protezione | Livello | Meccanismo Concettuale | Flag GCC (Abilitazione) |
| :--- | :--- | :--- | :--- |
| **NX / DEP** | CPU / OS | Impedisce l'esecuzione di codice in regioni dati (Stack/Heap) | Attivo di default (`-z noexecstack`) |
| **ASLR** | OS (Kernel) | Randomizza gli indirizzi base di Stack, Heap e librerie a ogni avvio | `/proc/sys/kernel/randomize_va_space=2` |
| **PIE** | Compilatore | Compila l'eseguibile come *Position Independent* per randomizzare anche `.text` | `-fPIE -pie` |
| **Stack Canary** | Compilatore | Inserisce un valore casuale prima dell'indirizzo di ritorno e lo verifica al rientro | `-fstack-protector-strong` |
| **Full RELRO** | Linker | Risolve la GOT all'avvio e la marca in sola lettura (`RO`) | `-Wl,-z,relro,-z,now` |

### Ispezione delle Protezioni con Strumenti Standard

```bash
# Verificare architettura e linking dinamico
file ./app_bin

# Ispezionare gli header di programma (es. GNU_STACK per verificare NX)
readelf -l ./app_bin | grep -E "GNU_STACK|GNU_RELRO"

# Verificare i simboli di sicurezza (es. __stack_chk_fail per Stack Canary)
nm -D ./app_bin 2>/dev/null | grep stack_chk

# Controllo rapido delle protezioni tramite checksec (se installato)
checksec --file=./app_bin
```

---

## 4. Classi Concettuali di Difetti di Memoria e Mitigazioni

### 4.1 Buffer Overflow e Stack Corruption
Si verifica quando un programma copia più dati in un buffer di dimensione fissa rispetto alla capacità allocata (es. uso improprio di funzioni C non limitate come `strcpy` o `gets`), sovrascrivendo variabili adiacenti o metadati dello stack frame.
- **Rimedio nel codice**: usare funzioni con controllo esplicito dei limiti (`strncpy`, `snprintf`, `fgets`), abilitare **Stack Canary**, **NX**, **PIE** e **ASLR**, o adottare linguaggi memory-safe (Rust, Go).

### 4.2 Return-Oriented Programming (ROP) — Concetto Architetturale
Quando **NX/DEP** impedisce di eseguire istruzioni dallo stack, la tecnica concettuale chiamata **ROP** riutilizza brevi sequenze di istruzioni già presenti nella sezione `.text` o nelle librerie legittime terminanti con `ret` (chiamate *gadget*).
- **Mitigazioni moderne**: **ASLR + PIE** (impediscono di conoscere gli indirizzi fissi dei gadget), **Full RELRO**, **Intel CET / ARM PAC (Pointer Authentication)** e **Control Flow Integrity (CFI)**.

### 4.3 Format String Vulnerabilities
Nasce quando un input controllato dall'utente viene passato direttamente come primo argomento (stringa di formato) a funzioni variadiche come `printf(user_input)` invece di `printf("%s", user_input)`.
- **Impatto concettuale**: può causare lettura indesiderata di dati dallo stack o alterazione della memoria interna del processo.
- **Rimedio nel codice**: specificare sempre una stringa di formato costante (`printf("%s", buf)`) e compilare con `-Wformat -Wformat-security -Werror=format-security` e `-D_FORTIFY_SOURCE=2`.

---

## 5. Analisi Statica, Dinamica e Fuzzing

### Strumenti Principali a Confronto

| Strumento | Categoria | Punti di Forza | Caso d'Uso Tipico |
| :--- | :--- | :--- | :--- |
| **Ghidra** | Analisi Statica / Decompilatore | Decompilazione ad alto livello (pseudo-C), supporto multi-architettura (x86, ARM, MIPS) | Comprensione rapida della logica applicativa complessa |
| **Radare2 / Rizin** | Analisi Statica CLI | Leggero, scriptabile da terminale, ottimo per automazione | Ispezione rapida di sezioni, simboli e xref via CLI |
| **GDB + pwndbg / PEDA** | Analisi Dinamica (Debugger) | Visualizzazione in tempo reale di registri, stack, disassembly e mappa memoria | Analisi di crash, verifica del flusso di esecuzione a runtime |
| **AFL++ / libFuzzer** | Coverage-Guided Fuzzing | Mutazione automatica degli input guidata dalla copertura del codice | Individuazione sistematica di crash e bug di parsing |

### Comandi Base di Analisi Statica e Dinamica

```bash
# Disassemblare la funzione main con objdump
objdump -d -M intel ./app_bin | sed -n '/<main>:/,/^$/p'

# Avviare una sessione di debug diagnostico con GDB
gdb -q ./app_bin
# All'interno di GDB:
# (gdb) info functions
# (gdb) disassemble main
# (gdb) break main
# (gdb) run
# (gdb) info registers
```

### Integrazione dei Sanitizer in Fase di Test (Fuzzing & QA)
Durante la verifica di robustezza del software, compilare il codice sorgente con **AddressSanitizer (ASan)** e **UndefinedBehaviorSanitizer (UBSan)** consente di intercettare immediatamente accessi fuori limite e *use-after-free*:

```bash
gcc -fsanitize=address,undefined -g -O1 parser.c -o parser_asan
```

> **Trappola d'esame**: Disabilitare **ASLR** a livello di kernel o compilare senza **PIE** sono due concetti distinti. Anche se ASLR è attivo sul sistema operativo (`randomize_va_space=2`), un binario compilato **senza PIE** mantiene indirizzi fissi per la propria sezione `.text` e la propria GOT, riducendo l'efficacia complessiva della randomizzazione.

---

## 6. Checklist Rapida del Capitolo

- [ ] Verificare sempre le 5 protezioni principali (`NX`, `ASLR`, `PIE`, `Canary`, `Full RELRO`) su ogni binario analizzato.
- [ ] Saper distinguere il ruolo di Ghidra (analisi statica/decompilazione), GDB (analisi dinamica) e AFL++ (fuzzing).
- [ ] Riconoscere i pattern insicuri in C (funzioni senza controllo lunghezza, format string non costante) e le relative correzioni di compilazione.
